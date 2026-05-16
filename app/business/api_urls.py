from django.urls import path

from . import api_views

urlpatterns = [
    # Public
    path("", api_views.BusinessListView.as_view(), name="api_business_list"),
    path("categories/", api_views.CategoryListView.as_view(), name="api_category_list"),
    # Dashboard (must be before <slug> catch-all)
    path("dashboard/profile/", api_views.DashboardProfileView.as_view(), name="api_dashboard_profile"),
    path("dashboard/analytics/", api_views.DashboardAnalyticsView.as_view(), name="api_dashboard_analytics"),
    path("dashboard/reply/", api_views.DashboardReplyView.as_view(), name="api_dashboard_reply"),
    path("dashboard/invite/", api_views.DashboardInviteView.as_view(), name="api_dashboard_invite"),
    path("dashboard/invitations/", api_views.DashboardInvitationListView.as_view(), name="api_dashboard_invitations"),
    path("dashboard/settings/", api_views.DashboardSettingsView.as_view(), name="api_dashboard_settings"),
    # Slug catch-all (must be last)
    path("<slug:slug>/", api_views.BusinessDetailView.as_view(), name="api_business_detail"),
]
