import random
import string

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    class UserType(models.TextChoices):
        CONSUMER = "CONSUMER", "Consumer"
        BUSINESS = "BUSINESS", "Business"

    user_type = models.CharField(max_length=10, choices=UserType.choices, default=UserType.CONSUMER)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)
    must_change_password = models.BooleanField(default=False)
    country = models.CharField(max_length=100, default="Nigeria")
    language = models.CharField(max_length=50, default="English (Nigeria)")

    @property
    def verification_pending(self):
        return hasattr(self, "identity_verification") and self.identity_verification.status == "PENDING"

    def __str__(self):
        return f"{self.email} ({self.user_type})"


class EmailOTP(models.Model):
    email = models.EmailField()
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_expired(self):
        return timezone.now() > self.created_at + timezone.timedelta(minutes=10)

    @classmethod
    def generate(cls, email):
        code = "".join(random.choices(string.digits, k=6))
        return cls.objects.create(email=email, code=code)

    def __str__(self):
        return f"OTP for {self.email}"


class IdentityVerification(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="identity_verification")
    id_document = models.FileField(upload_to="identity/documents/")
    selfie = models.ImageField(upload_to="identity/selfies/")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Verification for {self.user.email} ({self.status})"


class BusinessProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="business_profile")
    company_name = models.CharField(max_length=255)
    website = models.URLField(blank=True)
    job_title = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.company_name
