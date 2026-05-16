from django.conf import settings
from django.db import models
from django.utils.crypto import get_random_string


class Review(models.Model):
    business = models.ForeignKey(
        "business.Business", on_delete=models.CASCADE, related_name="reviews",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="written_reviews",
    )
    author_name = models.CharField(max_length=100, blank=True)
    author_email = models.EmailField(blank=True)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    title = models.CharField(max_length=200, blank=True)
    content = models.TextField()
    is_verified = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False, help_text="Admin approval for public visibility")
    is_rejected = models.BooleanField(default=False, help_text="Review rejected by business or admin")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.rating}★ — {self.title or 'No title'}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.business.update_rating_stats()

    def delete(self, *args, **kwargs):
        business = self.business
        super().delete(*args, **kwargs)
        business.update_rating_stats()


class ReviewReply(models.Model):
    review = models.OneToOneField(Review, on_delete=models.CASCADE, related_name="reply")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Review replies"

    def __str__(self):
        return f"Reply to: {self.review}"


class ReviewInvitation(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        SENT = "SENT", "Sent"
        OPENED = "OPENED", "Opened"
        COMPLETED = "COMPLETED", "Completed"
        FAILED = "FAILED", "Failed"

    business = models.ForeignKey(
        "business.Business", on_delete=models.CASCADE, related_name="review_invitations",
    )
    customer_name = models.CharField(max_length=150, blank=True)
    customer_email = models.EmailField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    token = models.CharField(max_length=32, unique=True, editable=False)
    sent_at = models.DateTimeField(null=True, blank=True)
    opened_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.token:
            self.token = get_random_string(32)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Invite to {self.customer_email} ({self.status})"


class ReviewLink(models.Model):
    business = models.OneToOneField(
        "business.Business", on_delete=models.CASCADE, related_name="review_link",
    )
    slug = models.SlugField(max_length=50, unique=True)
    visits = models.PositiveIntegerField(default=0)
    reviews_from_link = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review link: /r/{self.slug}"


class ReviewImage(models.Model):
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="reviews/images/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Image for {self.review}"


class ReviewVote(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="review_votes")
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name="votes")
    is_helpful = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["user", "review"]

    def __str__(self):
        return f"{'Helpful' if self.is_helpful else 'Not helpful'} vote on {self.review}"


class ReviewReport(models.Model):
    class Reason(models.TextChoices):
        SPAM = "SPAM", "Spam or fake review"
        OFFENSIVE = "OFFENSIVE", "Offensive or inappropriate"
        CONFLICT = "CONFLICT", "Conflict of interest"
        WRONG_BUSINESS = "WRONG_BUSINESS", "Wrong business"
        OTHER = "OTHER", "Other"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        REVIEWED = "REVIEWED", "Reviewed"
        RESOLVED = "RESOLVED", "Resolved"
        DISMISSED = "DISMISSED", "Dismissed"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="review_reports")
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name="reports")
    reason = models.CharField(max_length=20, choices=Reason.choices)
    details = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["user", "review"]

    def __str__(self):
        return f"Report on {self.review} by {self.user}"
