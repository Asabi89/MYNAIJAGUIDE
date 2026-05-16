from django.urls import path

from . import api_views

urlpatterns = [
    path("plans/", api_views.PlanListView.as_view(), name="plan-list"),
    path("current/", api_views.CurrentSubscriptionView.as_view(), name="subscription-current"),
    path("upgrade/", api_views.UpgradeView.as_view(), name="subscription-upgrade"),
]
