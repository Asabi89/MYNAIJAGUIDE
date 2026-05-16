from django.urls import path

from . import api_views

urlpatterns = [
    path("", api_views.ReviewListCreateView.as_view(), name="review-list-create"),
    path("<int:pk>/", api_views.ReviewDetailUpdateDeleteView.as_view(), name="review-detail"),
    path("<int:pk>/vote/", api_views.ReviewVoteView.as_view(), name="review-vote"),
    path("<int:pk>/report/", api_views.ReviewReportView.as_view(), name="review-report"),
]
