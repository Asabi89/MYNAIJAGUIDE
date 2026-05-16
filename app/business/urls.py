from django.urls import path

from . import views

urlpatterns = [
    path("", views.landing, name="business_landing"),
    # Dashboard
    path("dashboard/", views.dashboard_overview, name="dashboard_overview"),
    path("dashboard/reviews/", views.dashboard_reviews, name="dashboard_reviews"),
    path("dashboard/get-reviews/", views.dashboard_get_reviews, name="dashboard_get_reviews"),
    path("dashboard/analytics/", views.dashboard_analytics, name="dashboard_analytics"),
    path("dashboard/profile/", views.dashboard_profile, name="dashboard_profile"),
    path("dashboard/settings/", views.dashboard_settings, name="dashboard_settings"),
    path("dashboard/verify-business/", views.dashboard_verify_business, name="dashboard_verify_business"),
    path("dashboard/widgets/", views.dashboard_widgets, name="dashboard_widgets"),
    path("dashboard/manage-plan/", views.dashboard_manage_plan, name="dashboard_manage_plan"),
    path("dashboard/team/", views.dashboard_team, name="dashboard_team"),
    path("team/accept/<str:token>/", views.team_accept_invite, name="team_accept_invite"),
    path("dashboard/qr-code/", views.dashboard_qr_code, name="dashboard_qr_code"),
    path("dashboard/export/", views.dashboard_export, name="dashboard_export"),
    path("dashboard/export/csv/", views.dashboard_export_csv, name="dashboard_export_csv"),
    path("dashboard/export/pdf/", views.dashboard_export_pdf, name="dashboard_export_pdf"),
]
