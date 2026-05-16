from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils import timezone
from .models import BusinessProfile, IdentityVerification, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("email", "first_name", "last_name", "user_type", "is_verified", "email_verified", "is_active", "date_joined", "is_staff")
    list_filter = ("user_type", "is_verified", "is_staff", "is_active")
    search_fields = ("email", "first_name", "last_name")
    ordering = ("-date_joined",)
    list_per_page = 25
    date_hierarchy = "date_joined"
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Profile", {"fields": ("user_type", "phone", "avatar", "is_verified", "country", "language")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("Profile", {"fields": ("email", "user_type", "phone")}),
    )

    @admin.action(description="Verify selected users")
    def verify_users(self, request, queryset):
        queryset.update(is_verified=True)

    @admin.action(description="Unverify selected users")
    def unverify_users(self, request, queryset):
        queryset.update(is_verified=False)

    @admin.action(description="Activate selected users")
    def activate_users(self, request, queryset):
        queryset.update(is_active=True)

    @admin.action(description="Deactivate selected users")
    def deactivate_users(self, request, queryset):
        queryset.update(is_active=False)

    actions = [verify_users, unverify_users, activate_users, deactivate_users]


@admin.register(BusinessProfile)
class BusinessProfileAdmin(admin.ModelAdmin):
    list_display = ("company_name", "user", "website", "job_title")
    search_fields = ("company_name", "user__email")
    raw_id_fields = ("user",)


@admin.register(IdentityVerification)
class IdentityVerificationAdmin(admin.ModelAdmin):
    list_display = ["user_email", "status", "submitted_at", "reviewed_at"]
    list_filter = ["status"]
    search_fields = ["user__email", "user__first_name", "user__last_name"]
    readonly_fields = ["submitted_at"]
    list_per_page = 25

    @admin.display(description="User email")
    def user_email(self, obj):
        return obj.user.email

    @admin.action(description="Approve selected verifications")
    def approve_verifications(self, request, queryset):
        for verification in queryset.select_related("user"):
            verification.status = IdentityVerification.Status.APPROVED
            verification.reviewed_at = timezone.now()
            verification.save(update_fields=["status", "reviewed_at"])
            verification.user.is_verified = True
            verification.user.save(update_fields=["is_verified"])

    @admin.action(description="Reject selected verifications")
    def reject_verifications(self, request, queryset):
        for verification in queryset:
            verification.status = IdentityVerification.Status.REJECTED
            verification.reviewed_at = timezone.now()
            verification.save(update_fields=["status", "reviewed_at"])

    actions = [approve_verifications, reject_verifications]
