from django.conf import settings

from app.subscriptions.models import Plan, Subscription


def _get_context_business(user):
    """Get business owned by user, or their team's business."""
    business = getattr(user, "business", None)
    if business:
        return business
    from .models import TeamMember
    membership = TeamMember.objects.filter(
        user=user, status=TeamMember.Status.ACTIVE
    ).select_related("business").first()
    return membership.business if membership else None


def _get_owner_subscription(business):
    """Get the subscription from the business owner, not the current user."""
    if business and business.claimed_by:
        return getattr(business.claimed_by, "subscription", None)
    return None


def dashboard_context(request):
    if not request.user.is_authenticated or request.user.user_type != "BUSINESS":
        return {}

    business = _get_context_business(request.user)
    subscription = _get_owner_subscription(business)
    if subscription:
        plan = subscription.plan
        plan_tier = plan.tier
    else:
        plan = None
        plan_tier = Plan.Tier.FREE

    tier_order = [Plan.Tier.FREE, Plan.Tier.PRO, Plan.Tier.ENTERPRISE]
    user_level = tier_order.index(plan_tier) if plan_tier in tier_order else 0

    business_verified = business.is_verified if business else False

    # Determine user role for permission-aware UI
    from .models import TeamMember
    if business and business.claimed_by == request.user:
        user_role = "OWNER"
    else:
        membership = TeamMember.objects.filter(
            user=request.user, status=TeamMember.Status.ACTIVE, business=business
        ).first()
        user_role = membership.role if membership else "VIEWER"

    return {
        "dashboard_business": business,
        "current_plan": plan,
        "plan_tier": plan_tier,
        "plan_display": plan_tier.replace("_", " ").title() if plan_tier else "Free",
        "user_level": user_level,
        "can_get_reviews": user_level >= 1,
        "can_analytics": user_level >= 1,
        "can_widgets": user_level >= 1,
        "can_benchmark": user_level >= 2,
        "can_api": user_level >= 2,
        "business_verified": business_verified,
        "email_verified": request.user.email_verified,
        "paystack_public_key": getattr(settings, "PAYSTACK_PUBLIC_KEY", ""),
        "user_role": user_role,
        "is_owner": user_role == "OWNER",
        "is_admin_or_owner": user_role in ("OWNER", "ADMIN"),
        "is_manager_or_above": user_role in ("OWNER", "ADMIN", "MANAGER"),
    }

