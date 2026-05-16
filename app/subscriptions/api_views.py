from django.utils import timezone
from drf_spectacular.utils import extend_schema, extend_schema_view, inline_serializer
from rest_framework import serializers
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from app.accounts.permissions import IsBusiness

from .models import Plan, Subscription
from .serializers import PlanSerializer, SubscriptionSerializer, UpgradeSerializer


MessageSerializer = inline_serializer(
    "SubscriptionMessageResponse",
    fields={"message": serializers.CharField()},
)

CurrentSubscriptionFallbackSerializer = inline_serializer(
    "CurrentSubscriptionFallbackResponse",
    fields={
        "id": serializers.IntegerField(allow_null=True),
        "plan": serializers.DictField(),
        "status": serializers.CharField(),
        "is_yearly": serializers.BooleanField(),
        "started_at": serializers.DateTimeField(allow_null=True),
        "current_period_end": serializers.DateTimeField(allow_null=True),
    },
)

UpgradeResponseSerializer = inline_serializer(
    "UpgradeResponse",
    fields={
        "message": serializers.CharField(),
        "subscription": SubscriptionSerializer(),
    },
)


@extend_schema_view(
    get=extend_schema(
        tags=["Subscriptions"],
        summary="List active subscription plans",
        responses={200: PlanSerializer(many=True)},
    )
)
class PlanListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        plans = Plan.objects.filter(is_active=True)
        serializer = PlanSerializer(plans, many=True)
        return Response(serializer.data)


@extend_schema_view(
    get=extend_schema(
        tags=["Subscriptions"],
        summary="Get the authenticated business user's current subscription",
        responses={200: SubscriptionSerializer},
    )
)
class CurrentSubscriptionView(APIView):
    permission_classes = [IsAuthenticated, IsBusiness]

    def get(self, request):
        try:
            subscription = request.user.subscription
            serializer = SubscriptionSerializer(subscription)
            return Response(serializer.data)
        except Subscription.DoesNotExist:
            free_plan = Plan.objects.filter(tier=Plan.Tier.FREE).first()
            return Response({
                "id": None,
                "plan": PlanSerializer(free_plan).data if free_plan else {
                    "name": "Free",
                    "tier": "FREE",
                },
                "status": "ACTIVE",
                "is_yearly": False,
                "started_at": None,
                "current_period_end": None,
            })


@extend_schema_view(
    post=extend_schema(
        tags=["Subscriptions"],
        summary="Upgrade or downgrade a subscription",
        request=UpgradeSerializer,
        responses={200: UpgradeResponseSerializer},
    )
)
class UpgradeView(APIView):
    permission_classes = [IsAuthenticated, IsBusiness]

    def post(self, request):
        serializer = UpgradeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        plan = Plan.objects.get(pk=serializer.validated_data["plan_id"])
        billing = serializer.validated_data.get("billing", "monthly")
        is_yearly = billing == "yearly"

        try:
            subscription = request.user.subscription
        except Subscription.DoesNotExist:
            subscription = None

        if plan.tier == Plan.Tier.FREE:
            if subscription:
                subscription.plan = plan
                subscription.is_yearly = False
                subscription.status = Subscription.Status.ACTIVE
                subscription.current_period_end = None
                subscription.cancelled_at = timezone.now()
                subscription.save()
            return Response({"message": "Downgraded to Free."})

        period_days = 365 if is_yearly else 30
        period_end = timezone.now() + timezone.timedelta(days=period_days)

        if subscription:
            subscription.plan = plan
            subscription.is_yearly = is_yearly
            subscription.status = Subscription.Status.ACTIVE
            subscription.current_period_end = period_end
            subscription.cancelled_at = None
            subscription.save()
        else:
            subscription = Subscription.objects.create(
                user=request.user,
                plan=plan,
                is_yearly=is_yearly,
                status=Subscription.Status.ACTIVE,
                current_period_end=period_end,
            )

        return Response(
            {
                "message": f"Upgraded to {plan.name}!",
                "subscription": SubscriptionSerializer(subscription).data,
            },
            status=status.HTTP_200_OK,
        )

