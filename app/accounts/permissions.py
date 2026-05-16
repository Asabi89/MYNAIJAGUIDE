from rest_framework.permissions import BasePermission

from app.subscriptions.models import Plan


TIER_ORDER = [
    Plan.Tier.FREE,
    Plan.Tier.PRO,
    Plan.Tier.ENTERPRISE,
]


def _get_user_tier(user):
    try:
        subscription = user.subscription
    except user.__class__.subscription.RelatedObjectDoesNotExist:
        return Plan.Tier.FREE
    if subscription.is_active():
        return subscription.plan.tier
    return Plan.Tier.FREE


class IsConsumer(BasePermission):
    message = "Only consumer accounts can perform this action."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.user_type == "CONSUMER"
        )


class IsBusiness(BasePermission):
    message = "Only business accounts can perform this action."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.user_type == "BUSINESS"
        )


class IsEmailVerified(BasePermission):
    message = "You must verify your email before performing this action."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.email_verified
        )


class IsOwnerOrReadOnly(BasePermission):
    message = "You do not have permission to modify this object."

    def has_object_permission(self, request, view, obj):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        # Support both obj.user (related objects) and obj == user (User objects)
        owner = getattr(obj, "user", obj)
        return owner == request.user


def HasPlanTier(min_tier):
    """Factory that returns a permission class requiring a minimum plan tier."""

    min_index = TIER_ORDER.index(min_tier)

    class _HasPlanTier(BasePermission):
        message = f"This feature requires a {min_tier} plan or higher."

        def has_permission(self, request, view):
            if not request.user.is_authenticated:
                return False
            user_tier = _get_user_tier(request.user)
            user_index = TIER_ORDER.index(user_tier) if user_tier in TIER_ORDER else 0
            return user_index >= min_index

    _HasPlanTier.__name__ = f"HasPlanTier_{min_tier}"
    _HasPlanTier.__qualname__ = _HasPlanTier.__name__
    return _HasPlanTier


def HasPlanFeature(feature_name):
    """Factory that returns a permission class checking a specific plan feature flag."""

    class _HasPlanFeature(BasePermission):
        message = f"Your current plan does not include the '{feature_name}' feature."

        def has_permission(self, request, view):
            if not request.user.is_authenticated:
                return False
            try:
                subscription = request.user.subscription
            except request.user.__class__.subscription.RelatedObjectDoesNotExist:
                return False
            if subscription.is_active():
                return getattr(subscription.plan, feature_name, False)
            return False

    _HasPlanFeature.__name__ = f"HasPlanFeature_{feature_name}"
    _HasPlanFeature.__qualname__ = _HasPlanFeature.__name__
    return _HasPlanFeature

