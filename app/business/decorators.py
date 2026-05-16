from functools import wraps

from django.shortcuts import redirect

from app.subscriptions.models import Plan, Subscription


def _get_owner_subscription(user):
    """Get the subscription from the business owner, not the current user."""
    from .models import Business, TeamMember

    try:
        business = user.business
    except Business.DoesNotExist:
        membership = TeamMember.objects.filter(
            user=user, status=TeamMember.Status.ACTIVE
        ).select_related("business__claimed_by").first()
        business = membership.business if membership else None

    if business and business.claimed_by:
        return getattr(business.claimed_by, "subscription", None)
    return None


def business_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("login")
        if request.user.user_type != "BUSINESS":
            return redirect("home")
        return view_func(request, *args, **kwargs)
    return wrapper


def role_required(*allowed_roles):
    """Block team members whose role is not in allowed_roles.

    Business owners always pass. Use after @business_required.
    allowed_roles should be TeamMember.Role values, e.g. "ADMIN", "MANAGER".
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            from .models import Business, TeamMember

            user = request.user
            # Owners always pass
            try:
                if user.business:
                    return view_func(request, *args, **kwargs)
            except Business.DoesNotExist:
                pass

            membership = TeamMember.objects.filter(
                user=user, status=TeamMember.Status.ACTIVE
            ).first()
            if membership and membership.role not in allowed_roles:
                from django.contrib import messages
                messages.error(request, "You don't have permission to access this page.")
                return redirect("dashboard_overview")

            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def plan_required(*required_tiers):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            subscription = _get_owner_subscription(request.user)
            if not subscription:
                user_tier = Plan.Tier.FREE
            else:
                user_tier = subscription.plan.tier

            tier_order = [Plan.Tier.FREE, Plan.Tier.PRO, Plan.Tier.ENTERPRISE]
            user_level = tier_order.index(user_tier) if user_tier in tier_order else 0

            required_levels = [tier_order.index(t) for t in required_tiers if t in tier_order]
            min_required = min(required_levels) if required_levels else 0

            if user_level < min_required:
                request.upgrade_required = True
                request.required_plan = required_tiers[0] if required_tiers else Plan.Tier.PRO

            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator

