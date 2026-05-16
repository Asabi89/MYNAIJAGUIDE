from django.contrib import admin
from .models import Plan, Subscription


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ["name", "tier", "price_monthly", "price_yearly", "review_replies_per_month", "email_invites_per_month", "is_active", "sort_order"]
    list_editable = ["sort_order", "is_active"]


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ["user", "plan", "status", "is_yearly", "current_period_end", "started_at"]
    list_filter = ["status", "plan", "is_yearly"]
    search_fields = ["user__email"]
    raw_id_fields = ["user"]
