from django.contrib.sitemaps import Sitemap


class StaticSitemap(Sitemap):
    changefreq = "daily"
    priority = 1.0

    def items(self):
        return ["/", "/browse/"]

    def location(self, item):
        return item
