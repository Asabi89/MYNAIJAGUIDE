from django.urls import path

from . import views

urlpatterns = [
    path("api/business-search/", views.business_search_api, name="business_search_api"),
    path("write/", views.write_review, name="write_review"),
    path("my-reviews/", views.my_reviews, name="my_reviews"),
    path("<int:pk>/edit/", views.edit_review, name="edit_review"),
    path("<int:pk>/delete/", views.delete_review, name="delete_review"),
    path("<int:pk>/helpful/", views.toggle_helpful, name="toggle_helpful"),
    path("<int:pk>/report/", views.report_review, name="report_review"),
]
