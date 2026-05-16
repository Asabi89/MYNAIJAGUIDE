from rest_framework import serializers

from .models import Plan, Subscription


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = "__all__"


class SubscriptionSerializer(serializers.ModelSerializer):
    plan = PlanSerializer(read_only=True)

    class Meta:
        model = Subscription
        fields = [
            "id",
            "plan",
            "status",
            "is_yearly",
            "started_at",
            "current_period_end",
        ]


class UpgradeSerializer(serializers.Serializer):
    plan_id = serializers.IntegerField()
    billing = serializers.ChoiceField(
        choices=["monthly", "yearly"], default="monthly", required=False
    )

    def validate_plan_id(self, value):
        try:
            Plan.objects.get(pk=value, is_active=True)
        except Plan.DoesNotExist:
            raise serializers.ValidationError("Plan not found or inactive.")
        return value
