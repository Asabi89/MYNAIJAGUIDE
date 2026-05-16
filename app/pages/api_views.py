"""Small read-only API endpoints used by the homepage and browse experience."""

from django.db.models import Count
from drf_spectacular.utils import extend_schema, extend_schema_view, inline_serializer
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from app.business.models import Business, Category
from app.reviews.models import Review

from .models import HeroContent, SiteSettings
from .serializers import (
    BusinessSummarySerializer,
    CategorySummarySerializer,
    HeroContentSerializer,
    RecentReviewSerializer,
    SiteSettingsSerializer,
)


HomePageResponseSerializer = inline_serializer(
    "HomePageResponse",
    fields={
        "hero": HeroContentSerializer(),
        "recent_reviews": RecentReviewSerializer(many=True),
        "categories": CategorySummarySerializer(many=True),
        "most_visited": BusinessSummarySerializer(many=True),
        "best_in_city": serializers.CharField(),
        "best_in": BusinessSummarySerializer(many=True),
        "total_reviews": serializers.IntegerField(),
        "total_businesses": serializers.IntegerField(),
        "total_cities": serializers.IntegerField(),
    },
)


@extend_schema_view(
    get=extend_schema(
        tags=["Pages"],
        summary="Get homepage content payload",
        responses={200: HomePageResponseSerializer},
    )
)
class HomePageView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        hero = HeroContent.load()

        recent_reviews = (
            Review.objects.select_related("business")
            .order_by("-created_at")[:20]
        )

        categories = (
            Category.objects.filter(is_active=True)
            .annotate(business_count=Count("businesses"))
            .order_by("sort_order")[:8]
        )

        most_visited = (
            Business.objects.filter(review_count__gt=0)
            .order_by("-review_count")[:4]
        )

        best_city = (
            Business.objects.values("city")
            .annotate(cnt=Count("id"))
            .order_by("-cnt")
            .first()
        )
        best_in_city = best_city["city"] if best_city else "Lagos"

        best_in = (
            Business.objects.filter(city=best_in_city, review_count__gt=0)
            .order_by("-avg_rating")[:3]
        )

        return Response({
            "hero": HeroContentSerializer(hero).data,
            "recent_reviews": RecentReviewSerializer(recent_reviews, many=True).data,
            "categories": CategorySummarySerializer(categories, many=True).data,
            "most_visited": BusinessSummarySerializer(most_visited, many=True).data,
            "best_in_city": best_in_city,
            "best_in": BusinessSummarySerializer(best_in, many=True).data,
            "total_reviews": Review.objects.count(),
            "total_businesses": Business.objects.count(),
            "total_cities": Business.objects.values("city").distinct().count(),
        })


@extend_schema_view(
    get=extend_schema(
        tags=["Pages"],
        summary="Get public site settings",
        responses={200: SiteSettingsSerializer},
    )
)
class SiteSettingsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        settings = SiteSettings.load()
        return Response(SiteSettingsSerializer(settings).data)

