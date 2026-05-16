from django.conf import settings
from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    icon = models.CharField(
        max_length=50, blank=True,
        help_text="Icon class name, e.g. 'fa-utensils' or emoji",
    )
    icon_image = models.ImageField(
        upload_to="categories/icons/", blank=True, null=True,
        help_text="Upload a custom icon image (PNG/SVG recommended, ~128×128px)",
    )
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name_plural = "Categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Business(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=270, unique=True, blank=True)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="businesses",
    )
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to="business/logos/", blank=True, null=True)
    cover_image = models.ImageField(upload_to="business/covers/", blank=True, null=True)

    # Location
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default="Nigeria")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    # Contact
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)

    # Ownership
    claimed_by = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="business",
    )
    is_verified = models.BooleanField(default=False)

    # Aggregated stats (denormalized for performance)
    avg_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    review_count = models.PositiveIntegerField(default=0)

    # Notification preferences
    notify_new_review = models.BooleanField(default=True)
    notify_new_invitation = models.BooleanField(default=True)
    notify_weekly_digest = models.BooleanField(default=False)

    # Business hours (store as JSON text)
    business_hours = models.TextField(
        blank=True, default="",
        help_text="JSON string of business hours",
    )

    # Auto-reply
    auto_reply_enabled = models.BooleanField(default=False)
    auto_reply_message = models.TextField(blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-review_count", "-avg_rating"]
        verbose_name_plural = "Businesses"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Business.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def update_rating_stats(self):
        from app.reviews.models import Review
        stats = Review.objects.filter(business=self).aggregate(
            avg=models.Avg("rating"),
            count=models.Count("id"),
        )
        self.avg_rating = stats["avg"] or 0
        self.review_count = stats["count"]
        self.save(update_fields=["avg_rating", "review_count"])

    @property
    def location_display(self):
        parts = [p for p in [self.city, self.country] if p]
        return ", ".join(parts) if parts else self.country

    def __str__(self):
        return self.name


class TeamMember(models.Model):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        MANAGER = "MANAGER", "Manager"
        VIEWER = "VIEWER", "Viewer"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        ACTIVE = "ACTIVE", "Active"
        REVOKED = "REVOKED", "Revoked"

    business = models.ForeignKey(
        Business, on_delete=models.CASCADE, related_name="team_members",
    )
    email = models.EmailField()
    name = models.CharField(max_length=150, blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.VIEWER)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="team_memberships",
    )
    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="sent_invitations",
    )
    token = models.CharField(max_length=64, unique=True, editable=False)
    invited_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ["business", "email"]
        ordering = ["-invited_at"]

    def save(self, *args, **kwargs):
        if not self.token:
            from django.utils.crypto import get_random_string
            self.token = get_random_string(64)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.email} ({self.role}) — {self.business.name}"

