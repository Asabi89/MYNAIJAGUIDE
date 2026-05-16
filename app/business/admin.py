from django.contrib import admin
from .models import Business, Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "icon_preview", "is_active", "sort_order"]
    list_filter = ["is_active"]
    list_editable = ["sort_order", "is_active"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name"]
    fieldsets = (
        (None, {"fields": ("name", "slug", "description")}),
        ("Icon", {"fields": ("icon_image", "icon"), "description": "Upload an image or enter an emoji/class name."}),
        ("Settings", {"fields": ("is_active", "sort_order")}),
    )

    @admin.display(description="Icon")
    def icon_preview(self, obj):
        from django.utils.html import format_html
        if obj.icon_image:
            return format_html('<img src="{}" style="width:28px;height:28px;object-fit:contain;">', obj.icon_image.url)
        return obj.icon or "—"


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "city", "country", "claimed_by", "is_verified", "avg_rating", "review_count"]
    list_filter = ["is_verified", "category", "country", "city"]
    search_fields = ["name", "city", "state", "country"]
    prepopulated_fields = {"slug": ("name",)}
    raw_id_fields = ["claimed_by"]
    readonly_fields = ["avg_rating", "review_count", "created_at", "updated_at"]
    list_per_page = 25
    date_hierarchy = "created_at"

    @admin.action(description="Verify selected businesses")
    def verify_businesses(self, request, queryset):
        queryset.update(is_verified=True)

    @admin.action(description="Unverify selected businesses")
    def unverify_businesses(self, request, queryset):
        queryset.update(is_verified=False)

    actions = [verify_businesses, unverify_businesses]
