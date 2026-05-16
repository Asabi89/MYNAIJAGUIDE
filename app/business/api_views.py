"""REST API endpoints for business discovery and dashboard data."""

from django.core.mail import send_mail
from django.db.models import Avg, Count, Q
from django.utils import timezone
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view, inline_serializer
from rest_framework import serializers, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from app.accounts.permissions import IsBusiness
from app.reviews.models import Review, ReviewInvitation, ReviewReply

from .models import Business, Category
from .serializers import (
    BusinessAnalyticsSerializer,
    BusinessDetailSerializer,
    BusinessListSerializer,
    BusinessProfileSerializer,
    BusinessSettingsSerializer,
    CategorySerializer,
    ReviewInvitationCreateSerializer,
    ReviewInvitationListSerializer,
    ReviewReplyCreateSerializer,
)


def _get_user_business(user):
    try:
        return user.business
    except Business.DoesNotExist:
        return None


class BusinessPagination(PageNumberPagination):
    page_size = 12
    page_size_query_param = "page_size"
    max_page_size = 50


MessageSerializer = inline_serializer(
    "BusinessMessageResponse",
    fields={"message": serializers.CharField()},
)

DetailSerializer = inline_serializer(
    "BusinessDetailMessageResponse",
    fields={"detail": serializers.CharField()},
)

PaginatedBusinessListSerializer = inline_serializer(
    "PaginatedBusinessListResponse",
    fields={
        "count": serializers.IntegerField(),
        "next": serializers.CharField(allow_null=True),
        "previous": serializers.CharField(allow_null=True),
        "results": BusinessListSerializer(many=True),
    },
)

ReplyResponseSerializer = inline_serializer(
    "ReviewReplyResponse",
    fields={
        "message": serializers.CharField(),
        "reply": inline_serializer(
            "ReviewReplyPayload",
            fields={
                "id": serializers.IntegerField(),
                "content": serializers.CharField(),
                "created_at": serializers.DateTimeField(),
            },
        ),
    },
)

InviteResponseSerializer = inline_serializer(
    "ReviewInvitationResponse",
    fields={
        "message": serializers.CharField(),
        "invitation": ReviewInvitationListSerializer(),
    },
)


# ── Public endpoints ──────────────────────────────────────────────


@extend_schema_view(
    get=extend_schema(
        tags=["Businesses"],
        summary="List businesses",
        operation_id="business_list",
        parameters=[
            OpenApiParameter(name="q", description="Search by name, description, or city.", required=False, type=str),
            OpenApiParameter(name="category", description="Filter by category slug.", required=False, type=str),
            OpenApiParameter(name="rating", description="Minimum average rating.", required=False, type=float),
            OpenApiParameter(name="sort", description="Sort by most-reviewed, highest-rated, newest, or name.", required=False, type=str),
            OpenApiParameter(name="page", description="Pagination page number.", required=False, type=int),
            OpenApiParameter(name="page_size", description="Optional page size up to 50.", required=False, type=int),
        ],
        responses={200: PaginatedBusinessListSerializer},
    )
)
class BusinessListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        q = request.query_params.get("q", "")
        category = request.query_params.get("category", "")
        rating = request.query_params.get("rating", "")
        sort = request.query_params.get("sort", "most-reviewed")

        businesses = Business.objects.select_related("category").all()

        if q:
            businesses = businesses.filter(
                Q(name__icontains=q)
                | Q(description__icontains=q)
                | Q(city__icontains=q)
            )

        if category:
            businesses = businesses.filter(category__slug=category)

        if rating:
            businesses = businesses.filter(avg_rating__gte=rating)

        sort_options = {
            "most-reviewed": "-review_count",
            "highest-rated": "-avg_rating",
            "newest": "-created_at",
            "name": "name",
        }
        businesses = businesses.order_by(sort_options.get(sort, "-review_count"))

        paginator = BusinessPagination()
        page = paginator.paginate_queryset(businesses, request)
        serializer = BusinessListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)


@extend_schema_view(
    get=extend_schema(
        tags=["Businesses"],
        summary="Get one business by slug",
        operation_id="business_detail",
        responses={200: BusinessDetailSerializer, 404: DetailSerializer},
    )
)
class BusinessDetailView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug):
        try:
            business = Business.objects.select_related("category").get(slug=slug)
        except Business.DoesNotExist:
            return Response(
                {"detail": "Business not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = BusinessDetailSerializer(business)
        return Response(serializer.data)


@extend_schema_view(
    get=extend_schema(
        tags=["Businesses"],
        summary="List active categories",
        responses={200: CategorySerializer(many=True)},
    )
)
class CategoryListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        categories = (
            Category.objects.filter(is_active=True)
            .annotate(business_count=Count("businesses"))
            .order_by("sort_order", "name")
        )
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)


# ── Dashboard endpoints (business owner) ──────────────────────────


@extend_schema_view(
    get=extend_schema(
        tags=["Businesses"],
        summary="Get the authenticated business profile",
        responses={200: BusinessProfileSerializer, 404: DetailSerializer},
    ),
    put=extend_schema(
        tags=["Businesses"],
        summary="Replace the authenticated business profile",
        request=BusinessProfileSerializer,
        responses={200: BusinessProfileSerializer, 404: DetailSerializer},
    ),
    patch=extend_schema(
        tags=["Businesses"],
        summary="Partially update the authenticated business profile",
        request=BusinessProfileSerializer,
        responses={200: BusinessProfileSerializer, 404: DetailSerializer},
    ),
)
class DashboardProfileView(APIView):
    permission_classes = [IsAuthenticated, IsBusiness]

    def get(self, request):
        business = _get_user_business(request.user)
        if not business:
            return Response(
                {"detail": "No business profile found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = BusinessProfileSerializer(business)
        return Response(serializer.data)

    def put(self, request):
        business = _get_user_business(request.user)
        if not business:
            return Response(
                {"detail": "No business profile found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = BusinessProfileSerializer(business, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request):
        business = _get_user_business(request.user)
        if not business:
            return Response(
                {"detail": "No business profile found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = BusinessProfileSerializer(business, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


@extend_schema_view(
    get=extend_schema(
        tags=["Businesses"],
        summary="Get business analytics for the dashboard",
        responses={200: BusinessAnalyticsSerializer, 404: DetailSerializer},
    )
)
class DashboardAnalyticsView(APIView):
    permission_classes = [IsAuthenticated, IsBusiness]

    def get(self, request):
        business = _get_user_business(request.user)
        if not business:
            return Response(
                {"detail": "No business profile found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        now = timezone.now()
        thirty_days_ago = now - timezone.timedelta(days=30)
        reviews = Review.objects.filter(business=business)

        total_reviews = reviews.count()
        avg_rating = reviews.aggregate(avg=Avg("rating"))["avg"] or 0
        recent_count = reviews.filter(created_at__gte=thirty_days_ago).count()

        # Response rate
        replied_count = reviews.filter(reply__isnull=False).count()
        response_rate = round((replied_count / total_reviews * 100) if total_reviews > 0 else 0, 1)

        # Sentiment
        positive_count = reviews.filter(rating__gte=4).count()
        neutral_count = reviews.filter(rating=3).count()
        negative_count = reviews.filter(rating__lte=2).count()

        # Rating distribution
        rating_dist = {i: 0 for i in range(1, 6)}
        for entry in reviews.values("rating").annotate(count=Count("id")):
            rating_dist[entry["rating"]] = entry["count"]

        # Monthly volume + avg rating (last 12 months)
        monthly_volume = []
        monthly_ratings = []
        month_labels = []
        for i in range(11, -1, -1):
            month_start = (now.replace(day=1) - timezone.timedelta(days=i * 30)).replace(day=1)
            if i > 0:
                month_end = (now.replace(day=1) - timezone.timedelta(days=(i - 1) * 30)).replace(day=1)
            else:
                month_end = now
            m_reviews = reviews.filter(created_at__gte=month_start, created_at__lt=month_end)
            m_count = m_reviews.count()
            m_avg = m_reviews.aggregate(avg=Avg("rating"))["avg"] or 0
            monthly_volume.append(m_count)
            monthly_ratings.append(round(float(m_avg), 1))
            month_labels.append(month_start.strftime("%b"))

        data = {
            "total_reviews": total_reviews,
            "avg_rating": round(float(avg_rating), 1),
            "rating_distribution": rating_dist,
            "monthly_volume": monthly_volume,
            "monthly_ratings": monthly_ratings,
            "month_labels": month_labels,
            "positive_count": positive_count,
            "neutral_count": neutral_count,
            "negative_count": negative_count,
            "response_rate": response_rate,
            "recent_count": recent_count,
        }
        serializer = BusinessAnalyticsSerializer(data)
        return Response(serializer.data)


@extend_schema_view(
    post=extend_schema(
        tags=["Businesses"],
        summary="Post a reply to a review",
        request=ReviewReplyCreateSerializer,
        responses={201: ReplyResponseSerializer, 403: DetailSerializer, 404: DetailSerializer},
    )
)
class DashboardReplyView(APIView):
    permission_classes = [IsAuthenticated, IsBusiness]

    def post(self, request):
        business = _get_user_business(request.user)
        if not business:
            return Response(
                {"detail": "No business profile found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = ReviewReplyCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        review_id = serializer.validated_data["review_id"]
        content = serializer.validated_data["content"]

        # Verify review belongs to this business
        review = Review.objects.filter(id=review_id, business=business).first()
        if not review:
            return Response(
                {"detail": "Review not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check no existing reply
        if hasattr(review, "reply"):
            return Response(
                {"detail": "You have already replied to this review."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Enforce plan limit
        subscription = getattr(request.user, "subscription", None)
        limit = subscription.plan.review_replies_per_month if subscription else 5
        if limit != -1:
            month_start = timezone.now().replace(
                day=1, hour=0, minute=0, second=0, microsecond=0
            )
            replies_this_month = ReviewReply.objects.filter(
                user=request.user, created_at__gte=month_start
            ).count()
            if replies_this_month >= limit:
                return Response(
                    {
                        "detail": f"You've reached your monthly limit of {limit} review replies. "
                        "Upgrade your plan for more."
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

        reply = ReviewReply.objects.create(
            review=review, user=request.user, content=content
        )
        return Response(
            {
                "message": "Reply posted successfully.",
                "reply": {
                    "id": reply.id,
                    "content": reply.content,
                    "created_at": reply.created_at,
                },
            },
            status=status.HTTP_201_CREATED,
        )


@extend_schema_view(
    post=extend_schema(
        tags=["Businesses"],
        summary="Send a review invitation email",
        request=ReviewInvitationCreateSerializer,
        responses={201: InviteResponseSerializer, 403: DetailSerializer, 404: DetailSerializer},
    )
)
class DashboardInviteView(APIView):
    permission_classes = [IsAuthenticated, IsBusiness]

    def post(self, request):
        business = _get_user_business(request.user)
        if not business:
            return Response(
                {"detail": "No business profile found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = ReviewInvitationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        customer_name = serializer.validated_data.get("customer_name", "")
        customer_email = serializer.validated_data["customer_email"]

        # Enforce plan limit
        subscription = getattr(request.user, "subscription", None)
        limit = subscription.plan.email_invites_per_month if subscription else 0
        if limit == 0:
            return Response(
                {"detail": "Your plan does not include email invitations."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if limit != -1:
            now = timezone.now()
            sent_this_month = ReviewInvitation.objects.filter(
                business=business,
                status=ReviewInvitation.Status.SENT,
                sent_at__year=now.year,
                sent_at__month=now.month,
            ).count()
            if sent_this_month >= limit:
                return Response(
                    {
                        "detail": f"You've reached your monthly limit of "
                        f"{limit} email invitation(s)."
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

        now = timezone.now()
        invitation = ReviewInvitation(
            business=business,
            customer_name=customer_name,
            customer_email=customer_email,
            status=ReviewInvitation.Status.SENT,
            sent_at=now,
        )
        invitation.save()

        link = f"{request.scheme}://{request.get_host()}/r/{invitation.token}/"
        send_mail(
            subject=f"You're invited to review {business.name}",
            message=(
                f"Hi {customer_name or 'there'}!\n\n"
                f"We'd love to hear about your experience with {business.name}. "
                f"Please take a moment to share your feedback:\n\n"
                f"{link}\n\n"
                f"Thank you!"
            ),
            from_email=None,
            recipient_list=[customer_email],
        )

        return Response(
            {
                "message": "Invitation sent successfully.",
                "invitation": ReviewInvitationListSerializer(invitation).data,
            },
            status=status.HTTP_201_CREATED,
        )


@extend_schema_view(
    get=extend_schema(
        tags=["Businesses"],
        summary="List review invitations for the authenticated business",
        responses={200: ReviewInvitationListSerializer(many=True), 404: DetailSerializer},
    )
)
class DashboardInvitationListView(APIView):
    permission_classes = [IsAuthenticated, IsBusiness]

    def get(self, request):
        business = _get_user_business(request.user)
        if not business:
            return Response(
                {"detail": "No business profile found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        invitations = ReviewInvitation.objects.filter(business=business)
        serializer = ReviewInvitationListSerializer(invitations, many=True)
        return Response(serializer.data)


@extend_schema_view(
    get=extend_schema(
        tags=["Businesses"],
        summary="Get dashboard notification and auto-reply settings",
        responses={200: BusinessSettingsSerializer, 404: DetailSerializer},
    ),
    put=extend_schema(
        tags=["Businesses"],
        summary="Update dashboard notification and auto-reply settings",
        request=BusinessSettingsSerializer,
        responses={200: BusinessSettingsSerializer, 404: DetailSerializer},
    ),
)
class DashboardSettingsView(APIView):
    permission_classes = [IsAuthenticated, IsBusiness]

    def get(self, request):
        business = _get_user_business(request.user)
        if not business:
            return Response(
                {"detail": "No business profile found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = BusinessSettingsSerializer(business)
        return Response(serializer.data)

    def put(self, request):
        business = _get_user_business(request.user)
        if not business:
            return Response(
                {"detail": "No business profile found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = BusinessSettingsSerializer(business, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

