from django.contrib import admin
from .models import SiteSettings, HeroContent, Partner, Testimonial


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Branding", {"fields": ("site_name", "site_tagline", "logo", "logo_alt")}),
        ("Footer", {"fields": ("footer_description", "copyright_text", "footer_email")}),
        ("Social Links", {"fields": ("twitter_url", "facebook_url", "instagram_url", "linkedin_url")}),
        ("Review Moderation", {"fields": ("review_moderation_enabled",)}),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ["name", "is_active", "sort_order"]
    list_editable = ["is_active", "sort_order"]
    list_filter = ["is_active"]


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ["author_name", "author_title", "rating", "is_active", "sort_order"]
    list_editable = ["is_active", "sort_order"]
    list_filter = ["is_active", "rating"]


@admin.register(HeroContent)
class HeroContentAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Heading", {"fields": ("heading_line1", "heading_highlight", "subheading")}),
        ("Search", {"fields": ("search_placeholder",)}),
        ("Stats", {"fields": ("stat1_value", "stat1_label", "stat2_value", "stat2_label", "stat3_value", "stat3_label")}),
    )

    def has_add_permission(self, request):
        return not HeroContent.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
