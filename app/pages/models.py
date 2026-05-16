from django.db import models


class SiteSettings(models.Model):
    site_name = models.CharField(max_length=100, default="MyNaijaGuide")
    site_tagline = models.CharField(max_length=200, default="Trusted Business Reviews")
    logo = models.ImageField(upload_to="site/", blank=True, null=True)
    logo_alt = models.CharField(max_length=100, default="MyNaijaGuide")
    footer_description = models.TextField(
        default="Your trusted business review platform. Discover, review, and connect with businesses worldwide."
    )
    copyright_text = models.CharField(
        max_length=200, default="MyNaijaGuide. All rights reserved."
    )
    twitter_url = models.URLField(blank=True)
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    footer_email = models.EmailField(blank=True)
    review_moderation_enabled = models.BooleanField(
        default=False,
        help_text="When enabled, new reviews must be approved by admin before appearing publicly."
    )
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        SiteSettings.objects.exclude(pk=self.pk).delete()
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return self.site_name


class HeroContent(models.Model):
    heading_line1 = models.CharField(max_length=100, default="Every Review Builds")
    heading_highlight = models.CharField(max_length=100, default="Trust.")
    subheading = models.TextField(
        default="Read honest reviews, discover top-rated businesses, and share your experience with a global community."
    )
    search_placeholder = models.CharField(
        max_length=100, default="Search businesses, services..."
    )
    stat1_value = models.CharField(max_length=20, default="50K+")
    stat1_label = models.CharField(max_length=50, default="Reviews")
    stat2_value = models.CharField(max_length=20, default="10K+")
    stat2_label = models.CharField(max_length=50, default="Businesses")
    stat3_value = models.CharField(max_length=20, default="500+")
    stat3_label = models.CharField(max_length=50, default="Cities")
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        HeroContent.objects.exclude(pk=self.pk).delete()
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    class Meta:
        verbose_name = "Hero Content"
        verbose_name_plural = "Hero Content"

    def __str__(self):
        return self.heading_line1


class Partner(models.Model):
    name = models.CharField(max_length=100)
    logo = models.ImageField(upload_to="partners/", blank=True, null=True)
    logo_svg = models.TextField(blank=True, help_text="SVG markup for the partner logo")
    website = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ["sort_order"]

    def __str__(self):
        return self.name


class Testimonial(models.Model):
    author_name = models.CharField(max_length=100)
    author_title = models.CharField(max_length=200, help_text="e.g. CEO, Bloom Restaurants")
    content = models.TextField()
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], default=5)
    avatar_color_from = models.CharField(max_length=30, default="primary", help_text="Tailwind gradient from color")
    avatar_color_to = models.CharField(max_length=30, default="green-600", help_text="Tailwind gradient to color")
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ["sort_order"]

    def __str__(self):
        return f"{self.author_name} — {self.author_title}"
