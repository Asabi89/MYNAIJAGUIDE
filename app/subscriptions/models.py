from django.conf import settings
from django.db import models
from django.utils import timezone


class Plan(models.Model):
    class Tier(models.TextChoices):
        FREE = "FREE", "Free"
        PRO = "PRO", "Pro"
        ENTERPRISE = "ENTERPRISE", "Enterprise"

    name = models.CharField(max_length=50, unique=True)
    tier = models.CharField(max_length=20, choices=Tier.choices, unique=True)
    price_monthly = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    price_yearly = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    # Limits
    review_replies_per_month = models.IntegerField(default=5, help_text="-1 for unlimited")
    email_invites_per_month = models.IntegerField(default=0, help_text="-1 for unlimited")
    sms_invites_per_month = models.IntegerField(default=0, help_text="-1 for unlimited")
    team_members = models.IntegerField(default=1)
    # Feature flags
    has_analytics = models.BooleanField(default=False)
    has_review_widgets = models.BooleanField(default=False)
    has_competitor_benchmarking = models.BooleanField(default=False)
    has_sentiment_analysis = models.BooleanField(default=False)
    has_api_access = models.BooleanField(default=False)
    has_qr_code = models.BooleanField(default=False)
    has_review_templates = models.BooleanField(default=False)
    has_verified_badge = models.BooleanField(default=False)
    has_export = models.BooleanField(default=False)
    # Meta
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ["sort_order"]

    def __str__(self):
        return self.name


class Subscription(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        CANCELLED = "CANCELLED", "Cancelled"
        PAST_DUE = "PAST_DUE", "Past Due"
        TRIALING = "TRIALING", "Trialing"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="subscription")
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name="subscriptions")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    is_yearly = models.BooleanField(default=False)
    started_at = models.DateTimeField(auto_now_add=True)
    current_period_end = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    def is_active(self):
        return self.status in (self.Status.ACTIVE, self.Status.TRIALING)

    def has_feature(self, feature_name):
        return getattr(self.plan, feature_name, False)

    def get_limit(self, limit_name):
        return getattr(self.plan, limit_name, 0)

    def __str__(self):
        return f"{self.user.email} — {self.plan.name}"
