"""Root URL configuration for the server-rendered site and public API."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path
from django.views.generic import TemplateView
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from app.business.sitemaps import BusinessSitemap, CategorySitemap
from app.business.views import business_detail
from app.pages.sitemaps import StaticSitemap
from app.reviews.views import review_page_dispatcher

sitemaps = {
    "businesses": BusinessSitemap,
    "categories": CategorySitemap,
    "static": StaticSitemap,
}

urlpatterns = [
    path("admin/", admin.site.urls),
    # Server-rendered routes for the web experience.
    path("accounts/", include("app.accounts.urls")),
    path("for-business/", include("app.business.urls")),
    path("for-business/dashboard/", include("app.subscriptions.urls")),
    path("business/<slug:slug>/", business_detail, name="business_detail"),
    path("r/<str:identifier>/", review_page_dispatcher, name="review_page"),
    path("reviews/", include("app.reviews.urls")),
    path("", include("app.pages.urls")),
    # API routes exposed for the frontend and third-party integrations.
    path("api/v1/auth/", include("app.accounts.api_urls")),
    path("api/v1/reviews/", include("app.reviews.api_urls")),
    path("api/v1/businesses/", include("app.business.api_urls")),
    path("api/v1/subscriptions/", include("app.subscriptions.api_urls")),
    path("api/v1/pages/", include("app.pages.api_urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="api_schema"),
    path(
        "api/schema/swagger-ui/",
        SpectacularSwaggerView.as_view(url_name="api_schema"),
        name="api_schema_swagger_ui",
    ),
    path(
        "api/schema/redoc/",
        SpectacularRedocView.as_view(url_name="api_schema"),
        name="api_schema_redoc",
    ),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="django.contrib.sitemaps.views.sitemap"),
    path("robots.txt", TemplateView.as_view(template_name="robots.txt", content_type="text/plain"), name="robots_txt"),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
