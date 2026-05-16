from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from app.reviews.models import Review, ReviewInvitation, ReviewReply
from .models import Business, Category


class CategorySerializer(serializers.ModelSerializer):
    business_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "icon", "description", "business_count"]


class BusinessListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", default="", read_only=True)

    class Meta:
        model = Business
        fields = [
            "id", "name", "slug", "category_name", "logo",
            "city", "state", "avg_rating", "review_count",
        ]


class ReviewSummarySerializer(serializers.ModelSerializer):
    reply = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = [
            "id", "author_name", "rating", "title", "content",
            "is_verified", "created_at", "reply",
        ]

    @extend_schema_field(
        serializers.DictField(
            child=serializers.CharField(),
            allow_null=True,
        )
    )
    def get_reply(self, obj):
        try:
            return {"content": obj.reply.content, "created_at": obj.reply.created_at}
        except ReviewReply.DoesNotExist:
            return None


class BusinessDetailSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", default="", read_only=True)
    rating_distribution = serializers.SerializerMethodField()
    recent_reviews = serializers.SerializerMethodField()

    class Meta:
        model = Business
        fields = [
            "id", "name", "slug", "category", "category_name",
            "description", "logo", "cover_image",
            "address", "city", "state", "country",
            "phone", "email", "website",
            "is_verified", "avg_rating", "review_count",
            "created_at", "updated_at",
            "rating_distribution", "recent_reviews",
        ]

    @extend_schema_field(serializers.DictField(child=serializers.IntegerField()))
    def get_rating_distribution(self, obj):
        from django.db.models import Count
        dist = {i: 0 for i in range(1, 6)}
        for entry in obj.reviews.values("rating").annotate(count=Count("id")):
            dist[entry["rating"]] = entry["count"]
        return dist

    @extend_schema_field(ReviewSummarySerializer(many=True))
    def get_recent_reviews(self, obj):
        reviews = obj.reviews.select_related("reply")[:5]
        return ReviewSummarySerializer(reviews, many=True).data


class BusinessProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Business
        fields = [
            "id", "name", "slug", "description", "logo", "cover_image",
            "address", "city", "state", "country",
            "phone", "email", "website", "category",
            "avg_rating", "review_count", "is_verified",
            "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "slug", "avg_rating", "review_count",
            "is_verified", "created_at", "updated_at",
        ]


class BusinessSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Business
        fields = [
            "notify_new_review", "notify_new_invitation", "notify_weekly_digest",
            "auto_reply_enabled", "auto_reply_message",
        ]


class BusinessAnalyticsSerializer(serializers.Serializer):
    total_reviews = serializers.IntegerField()
    avg_rating = serializers.FloatField()
    rating_distribution = serializers.DictField()
    monthly_volume = serializers.ListField(child=serializers.IntegerField())
    monthly_ratings = serializers.ListField(child=serializers.FloatField())
    month_labels = serializers.ListField(child=serializers.CharField())
    positive_count = serializers.IntegerField()
    neutral_count = serializers.IntegerField()
    negative_count = serializers.IntegerField()
    response_rate = serializers.FloatField()
    recent_count = serializers.IntegerField()


class ReviewReplyCreateSerializer(serializers.Serializer):
    review_id = serializers.IntegerField()
    content = serializers.CharField()


class ReviewInvitationCreateSerializer(serializers.Serializer):
    customer_name = serializers.CharField(max_length=150, required=False, default="")
    customer_email = serializers.EmailField()


class ReviewInvitationListSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewInvitation
        fields = [
            "id", "customer_name", "customer_email",
            "status", "sent_at", "created_at",
        ]

