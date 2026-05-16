from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('browse/', views.browse, name='browse'),
    path('categories/', views.categories, name='categories'),
    path('about/', views.about, name='about'),
    path('help/', views.help_center, name='help_center'),
    path('faq/', views.faq, name='faq'),
    path('terms/', views.terms, name='terms'),
    path('cookies/', views.cookie_policy, name='cookie_policy'),
    path('api/best-in/', views.api_best_in, name='api_best_in'),
    path('api/cities/', views.api_cities_by_country, name='api_cities_by_country'),
]
