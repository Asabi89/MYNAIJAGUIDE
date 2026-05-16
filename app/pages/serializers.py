from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from app.business.models import Business, Category
from app.reviews.models import Review

from .models import HeroContent, SiteSettings


class SiteSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSettings
        fields = [
            "site_name",
            "site_tagline",
            "logo",
            "logo_alt",
            "footer_description",
            "copyright_text",
            "twitter_url",
            "facebook_url",
            "instagram_url",
            "linkedin_url",
            "footer_email",
            "updated_at",
        ]


class HeroContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = HeroContent
        fields = [
            "heading_line1",
            "heading_highlight",
            "subheading",
            "search_placeholder",
            "stat1_value",
            "stat1_label",
            "stat2_value",
            "stat2_label",
            "stat3_value",
            "stat3_label",
            "updated_at",
        ]


class RecentReviewSerializer(serializers.ModelSerializer):
    business_name = serializers.CharField(source="business.name", read_only=True)
    business_slug = serializers.CharField(source="business.slug", read_only=True)
    content = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = [
            "id",
            "business_name",
            "business_slug",
            "author_name",
            "rating",
            "title",
            "content",
            "created_at",
        ]

    @extend_schema_field(serializers.CharField())
    def get_content(self, obj):
        if obj.content and len(obj.content) > 200:
            return obj.content[:200] + "..."
        return obj.content


class CategorySummarySerializer(serializers.ModelSerializer):
    business_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "icon", "business_count"]


class BusinessSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Business
        fields = [
            "id",
            "name",
            "slug",
            "avg_rating",
            "review_count",
            "city",
            "logo",
        ]

