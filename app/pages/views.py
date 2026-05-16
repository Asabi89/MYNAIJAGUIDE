"""Public marketing and discovery pages shown to visitors and signed-in users."""

from django.core.paginator import Paginator
from django.db import models
from django.db.models import Avg, Count
from django.http import JsonResponse
from django.shortcuts import render

from app.business.models import Business, Category
from app.reviews.models import Review

from .models import HeroContent


def home(request):
    recent_reviews = Review.objects.select_related('business').order_by('-created_at')[:20]

    categories = (
        Category.objects.filter(is_active=True)
        .annotate(business_count=Count('businesses'))
        .order_by('sort_order')[:8]
    )

    top_rated = (
        Business.objects.annotate(
            real_review_count=Count('reviews'),
            real_avg_rating=Avg('reviews__rating'),
        )
        .filter(real_review_count__gt=0)
        .order_by('-real_avg_rating', '-real_review_count')[:4]
    )

    top_category = (
        Category.objects.filter(is_active=True)
        .annotate(cnt=Count('businesses'))
        .order_by('-cnt')
        .first()
    )
    best_in_category = top_category if top_category else None

    best_in = (
        Business.objects.filter(category=top_category)
        .annotate(
            real_review_count=Count('reviews'),
            real_avg_rating=Avg('reviews__rating'),
        )
        .filter(real_review_count__gt=0)
        .order_by('-real_avg_rating')[:3]
    ) if top_category else Business.objects.none()

    popular_cities = (
        Business.objects.exclude(city='')
        .filter(country='Nigeria')
        .values('city')
        .annotate(business_count=Count('id'))
        .order_by('-business_count')[:8]
    )

    context = {
        'hero': HeroContent.load(),
        'recent_reviews': recent_reviews,
        'categories': categories,
        'top_rated': top_rated,
        'best_in_category': best_in_category,
        'best_in': best_in,
        'popular_cities': popular_cities,
        'total_reviews': Review.objects.count(),
        'total_businesses': Business.objects.count(),
        'total_cities': Business.objects.values('city').distinct().count(),
    }
    return render(request, 'pages/home.html', context)


def about(request):
    context = {
        'total_reviews': Review.objects.count(),
        'total_businesses': Business.objects.count(),
        'total_cities': Business.objects.values('city').distinct().count(),
    }
    return render(request, 'pages/about.html', context)


def help_center(request):
    return render(request, 'pages/help.html')


def faq(request):
    return render(request, 'pages/faq.html')


def terms(request):
    return render(request, 'pages/terms.html')


def cookie_policy(request):
    return render(request, 'pages/cookies.html')


def categories(request):
    cats = (
        Category.objects.filter(is_active=True)
        .annotate(business_count=Count('businesses'))
        .order_by('sort_order', 'name')
    )

    total_categories = Category.objects.filter(is_active=True).count()
    total_businesses = Business.objects.count()

    context = {
        'categories': cats,
        'total_categories': total_categories,
        'total_businesses': total_businesses,
    }
    return render(request, 'pages/categories.html', context)


def browse(request):
    q = request.GET.get('q', '')
    category = request.GET.get('category', '')
    rating = request.GET.get('rating', '')
    sort = request.GET.get('sort', 'most-reviewed')
    page = request.GET.get('page', 1)

    businesses = Business.objects.annotate(
        real_review_count=Count('reviews'),
        real_avg_rating=Avg('reviews__rating'),
    )

    if q:
        businesses = businesses.filter(
            models.Q(name__icontains=q)
            | models.Q(description__icontains=q)
            | models.Q(city__icontains=q)
        )

    if category:
        businesses = businesses.filter(category__slug=category)

    if rating:
        businesses = businesses.filter(real_avg_rating__gte=rating)

    if sort == 'highest-rated':
        businesses = businesses.filter(real_review_count__gt=0).order_by('-real_avg_rating', '-real_review_count')
    else:
        sort_options = {
            'most-reviewed': '-real_review_count',
            'newest': '-created_at',
            'name': 'name',
        }
        businesses = businesses.order_by(sort_options.get(sort, '-real_review_count'))

    paginator = Paginator(businesses, 12)
    page_obj = paginator.get_page(page)

    context = {
        'businesses': page_obj,
        'page_obj': page_obj,
        'categories': Category.objects.filter(is_active=True),
        'q': q,
        'category': category,
        'rating': rating,
        'sort': sort,
    }
    return render(request, 'pages/browse.html', context)


def api_cities_by_country(request):
    country = request.GET.get('country', 'Nigeria')
    cities = (
        Business.objects.exclude(city='')
        .filter(country__iexact=country)
        .values('city')
        .annotate(business_count=Count('id'))
        .order_by('-business_count')[:8]
    )
    return JsonResponse({
        'country': country,
        'cities': [
            {'city': c['city'], 'business_count': c['business_count']}
            for c in cities
        ],
    })


def api_best_in(request):
    slug = request.GET.get('category', '')
    if not slug:
        return JsonResponse({'error': 'category required'}, status=400)

    cat = Category.objects.filter(slug=slug, is_active=True).first()
    if not cat:
        return JsonResponse({'error': 'not found'}, status=404)

    businesses = (
        Business.objects.filter(category=cat)
        .annotate(
            real_review_count=Count('reviews'),
            real_avg_rating=Avg('reviews__rating'),
        )
        .filter(real_review_count__gt=0)
        .order_by('-real_avg_rating')[:3]
    )

    return JsonResponse({
        'category': {'name': cat.name, 'slug': cat.slug},
        'businesses': [
            {
                'name': b.name,
                'slug': b.slug,
                'category': cat.name,
                'city': b.city or '',
                'avg_rating': float(b.real_avg_rating or 0),
                'review_count': b.real_review_count,
                'is_verified': b.is_verified,
                'logo': b.logo.url if b.logo else '',
                'cover_image': b.cover_image.url if b.cover_image else '',
            }
            for b in businesses
        ],
    })

