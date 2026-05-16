from django.contrib.sitemaps import Sitemap
from .models import Business, Category


class BusinessSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return Business.objects.all()

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return f"/business/{obj.slug}/"


class CategorySitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.6

    def items(self):
        return Category.objects.filter(is_active=True)

    def location(self, obj):
        return f"/browse/?category={obj.slug}"
