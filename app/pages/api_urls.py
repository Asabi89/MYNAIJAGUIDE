from django.urls import path

from .api_views import HomePageView, SiteSettingsView

urlpatterns = [
    path("home/", HomePageView.as_view(), name="api-home"),
    path("site-settings/", SiteSettingsView.as_view(), name="api-site-settings"),
]
