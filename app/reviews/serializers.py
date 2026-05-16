from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from app.business.models import Business
from .models import Review, ReviewReply, ReviewReport, ReviewVote


class ReviewReplySerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewReply
        fields = ["content", "created_at"]
        read_only_fields = ["created_at"]


class ReviewListSerializer(serializers.ModelSerializer):
    business_id = serializers.IntegerField(source="business.id", read_only=True)
    business_name = serializers.CharField(source="business.name", read_only=True)
    business_slug = serializers.SlugField(source="business.slug", read_only=True)
    helpful_count = serializers.IntegerField(read_only=True)
    reply = ReviewReplySerializer(read_only=True)

    class Meta:
        model = Review
        fields = [
            "id",
            "business_id",
            "business_name",
            "business_slug",
            "author_name",
            "rating",
            "title",
            "content",
            "is_verified",
            "created_at",
            "helpful_count",
            "reply",
        ]


class ReviewDetailSerializer(serializers.ModelSerializer):
    business_id = serializers.IntegerField(source="business.id", read_only=True)
    business_name = serializers.CharField(source="business.name", read_only=True)
    business_slug = serializers.SlugField(source="business.slug", read_only=True)
    helpful_count = serializers.IntegerField(read_only=True)
    user_vote = serializers.SerializerMethodField()
    reply = ReviewReplySerializer(read_only=True)

    class Meta:
        model = Review
        fields = [
            "id",
            "business_id",
            "business_name",
            "business_slug",
            "author_name",
            "rating",
            "title",
            "content",
            "is_verified",
            "created_at",
            "updated_at",
            "helpful_count",
            "user_vote",
            "reply",
        ]

    @extend_schema_field(serializers.BooleanField(allow_null=True))
    def get_user_vote(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return None
        vote = obj.votes.filter(user=request.user).first()
        if vote is None:
            return None
        return vote.is_helpful


class ReviewCreateSerializer(serializers.Serializer):
    business_id = serializers.IntegerField()
    rating = serializers.IntegerField(min_value=1, max_value=5)
    title = serializers.CharField(max_length=200, required=False, allow_blank=True, default="")
    content = serializers.CharField()

    def validate_business_id(self, value):
        try:
            self._business = Business.objects.get(pk=value)
        except Business.DoesNotExist:
            raise serializers.ValidationError("Business not found.")
        return value

    def validate(self, attrs):
        user = self.context["request"].user
        if Review.objects.filter(business_id=attrs["business_id"], author=user).exists():
            raise serializers.ValidationError(
                {"business_id": "You have already reviewed this business."}
            )
        return attrs

    def create(self, validated_data):
        user = self.context["request"].user
        review = Review.objects.create(
            business=self._business,
            author=user,
            author_name=user.get_full_name() or user.email,
            author_email=user.email,
            is_verified=user.email_verified,
            rating=validated_data["rating"],
            title=validated_data.get("title", ""),
            content=validated_data["content"],
        )
        return review


class ReviewUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ["rating", "title", "content"]

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value


class ReviewVoteSerializer(serializers.Serializer):
    is_helpful = serializers.BooleanField(default=True)


class ReviewReportSerializer(serializers.Serializer):
    reason = serializers.ChoiceField(choices=ReviewReport.Reason.choices)
    details = serializers.CharField(required=False, allow_blank=True, default="")

