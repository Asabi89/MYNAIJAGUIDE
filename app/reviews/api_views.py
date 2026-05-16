from django.db.models import Count, Q
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view, inline_serializer
from rest_framework import serializers
from rest_framework import status
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Review, ReviewReport, ReviewVote
from .serializers import (
    ReviewCreateSerializer,
    ReviewDetailSerializer,
    ReviewListSerializer,
    ReviewReportSerializer,
    ReviewUpdateSerializer,
    ReviewVoteSerializer,
)


def _annotate_helpful_count(qs):
    return qs.annotate(helpful_count=Count("votes", filter=Q(votes__is_helpful=True)))


VoteResponseSerializer = inline_serializer(
    "ReviewVoteResponse",
    fields={
        "action": serializers.CharField(),
        "helpful_count": serializers.IntegerField(),
    },
)

ReportResponseSerializer = inline_serializer(
    "ReviewReportResponse",
    fields={"message": serializers.CharField()},
)

DetailSerializer = inline_serializer(
    "ReviewDetailMessageResponse",
    fields={"detail": serializers.CharField()},
)


@extend_schema_view(
    get=extend_schema(
        tags=["Reviews"],
        summary="List reviews",
        parameters=[
            OpenApiParameter(name="business", description="Filter by business slug.", required=False, type=str),
            OpenApiParameter(name="rating", description="Filter by exact rating.", required=False, type=int),
            OpenApiParameter(name="sort", description="Sort by newest, highest, or lowest.", required=False, type=str),
            OpenApiParameter(name="page", description="Pagination page number.", required=False, type=int),
        ],
        responses={200: ReviewListSerializer(many=True)},
    ),
    post=extend_schema(
        tags=["Reviews"],
        summary="Create a review",
        request=ReviewCreateSerializer,
        responses={201: ReviewDetailSerializer},
    ),
)
class ReviewListCreateView(ListAPIView):
    serializer_class = ReviewListSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated()]
        return [AllowAny()]

    def get_queryset(self):
        qs = Review.objects.select_related("business", "reply")
        qs = _annotate_helpful_count(qs)

        business_slug = self.request.query_params.get("business")
        if business_slug:
            qs = qs.filter(business__slug=business_slug)

        rating = self.request.query_params.get("rating")
        if rating:
            qs = qs.filter(rating=rating)

        sort = self.request.query_params.get("sort", "newest")
        if sort == "highest":
            qs = qs.order_by("-rating", "-created_at")
        elif sort == "lowest":
            qs = qs.order_by("rating", "-created_at")
        else:
            qs = qs.order_by("-created_at")

        return qs

    def post(self, request, *args, **kwargs):
        serializer = ReviewCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        review = serializer.save()
        detail_qs = _annotate_helpful_count(
            Review.objects.filter(pk=review.pk).select_related("business", "reply")
        )
        output = ReviewDetailSerializer(detail_qs.first(), context={"request": request})
        return Response(output.data, status=status.HTTP_201_CREATED)


@extend_schema_view(
    get=extend_schema(
        tags=["Reviews"],
        summary="Get one review",
        responses={200: ReviewDetailSerializer, 404: DetailSerializer},
    ),
    put=extend_schema(
        tags=["Reviews"],
        summary="Replace one of the authenticated user's reviews",
        request=ReviewUpdateSerializer,
        responses={200: ReviewDetailSerializer, 403: DetailSerializer, 404: DetailSerializer},
    ),
    patch=extend_schema(
        tags=["Reviews"],
        summary="Partially update one of the authenticated user's reviews",
        request=ReviewUpdateSerializer,
        responses={200: ReviewDetailSerializer, 403: DetailSerializer, 404: DetailSerializer},
    ),
    delete=extend_schema(
        tags=["Reviews"],
        summary="Delete one of the authenticated user's reviews",
        responses={204: None, 403: DetailSerializer, 404: DetailSerializer},
    ),
)
class ReviewDetailUpdateDeleteView(RetrieveAPIView):
    serializer_class = ReviewDetailSerializer

    def get_permissions(self):
        if self.request.method in ("PUT", "PATCH", "DELETE"):
            return [IsAuthenticated()]
        return [AllowAny()]

    def get_queryset(self):
        return _annotate_helpful_count(
            Review.objects.select_related("business", "reply")
        )

    def _check_ownership(self, review):
        if review.author != self.request.user:
            return Response(
                {"detail": "You do not have permission to modify this review."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return None

    def put(self, request, *args, **kwargs):
        review = self.get_object()
        error = self._check_ownership(review)
        if error:
            return error
        serializer = ReviewUpdateSerializer(review, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        detail_qs = _annotate_helpful_count(
            Review.objects.filter(pk=review.pk).select_related("business", "reply")
        )
        output = ReviewDetailSerializer(detail_qs.first(), context={"request": request})
        return Response(output.data)

    def patch(self, request, *args, **kwargs):
        review = self.get_object()
        error = self._check_ownership(review)
        if error:
            return error
        serializer = ReviewUpdateSerializer(review, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        detail_qs = _annotate_helpful_count(
            Review.objects.filter(pk=review.pk).select_related("business", "reply")
        )
        output = ReviewDetailSerializer(detail_qs.first(), context={"request": request})
        return Response(output.data)

    def delete(self, request, *args, **kwargs):
        review = self.get_object()
        error = self._check_ownership(review)
        if error:
            return error
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema_view(
    post=extend_schema(
        tags=["Reviews"],
        summary="Toggle a helpful vote on a review",
        request=ReviewVoteSerializer,
        responses={200: VoteResponseSerializer, 404: DetailSerializer},
    )
)
class ReviewVoteView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            review = Review.objects.get(pk=pk)
        except Review.DoesNotExist:
            return Response(
                {"detail": "Review not found."}, status=status.HTTP_404_NOT_FOUND,
            )
        serializer = ReviewVoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        vote, created = ReviewVote.objects.get_or_create(
            user=request.user,
            review=review,
            defaults={"is_helpful": serializer.validated_data["is_helpful"]},
        )
        if not created:
            vote.delete()
            action = "removed"
        else:
            action = "added"

        helpful_count = review.votes.filter(is_helpful=True).count()
        return Response({"action": action, "helpful_count": helpful_count})


@extend_schema_view(
    post=extend_schema(
        tags=["Reviews"],
        summary="Report a review",
        request=ReviewReportSerializer,
        responses={201: ReportResponseSerializer, 400: DetailSerializer, 404: DetailSerializer},
    )
)
class ReviewReportView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            review = Review.objects.get(pk=pk)
        except Review.DoesNotExist:
            return Response(
                {"detail": "Review not found."}, status=status.HTTP_404_NOT_FOUND,
            )

        if ReviewReport.objects.filter(user=request.user, review=review).exists():
            return Response(
                {"detail": "You have already reported this review."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = ReviewReportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ReviewReport.objects.create(
            user=request.user,
            review=review,
            reason=serializer.validated_data["reason"],
            details=serializer.validated_data.get("details", ""),
        )
        return Response(
            {"message": "Review reported successfully."}, status=status.HTTP_201_CREATED,
        )
