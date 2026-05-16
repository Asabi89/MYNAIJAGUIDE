from django import forms
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError

from app.business.models import Business
from .models import User, BusinessProfile


class ConsumerSignupForm(forms.Form):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()
    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email=email).exists():
            raise ValidationError("A user with this email already exists.")
        return email

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get("password1")
        p2 = cleaned.get("password2")
        if p1 and p2 and p1 != p2:
            raise ValidationError("Passwords do not match.")
        return cleaned

    def save(self):
        data = self.cleaned_data
        email = data["email"]
        user = User.objects.create_user(
            username=email,
            email=email,
            first_name=data["first_name"],
            last_name=data["last_name"],
            password=data["password1"],
            user_type=User.UserType.CONSUMER,
        )
        return user


class BusinessSignupForm(forms.Form):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()
    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)
    company_name = forms.CharField(max_length=255)
    website = forms.URLField(required=False)
    phone = forms.CharField(max_length=20, required=False)
    job_title = forms.CharField(max_length=100, required=False)

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email=email).exists():
            raise ValidationError("A user with this email already exists.")
        return email

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get("password1")
        p2 = cleaned.get("password2")
        if p1 and p2 and p1 != p2:
            raise ValidationError("Passwords do not match.")
        return cleaned

    def save(self):
        data = self.cleaned_data
        email = data["email"]
        user = User.objects.create_user(
            username=email,
            email=email,
            first_name=data["first_name"],
            last_name=data["last_name"],
            password=data["password1"],
            user_type=User.UserType.BUSINESS,
            phone=data.get("phone", ""),
        )
        BusinessProfile.objects.create(
            user=user,
            company_name=data["company_name"],
            website=data.get("website", ""),
            job_title=data.get("job_title", ""),
            phone=data.get("phone", ""),
        )
        Business.objects.create(
            name=data["company_name"],
            claimed_by=user,
            website=data.get("website", ""),
            phone=data.get("phone", ""),
            country="Nigeria",
        )
        return user


class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, expected_user_type=None, **kwargs):
        self.user_cache = None
        self.expected_user_type = expected_user_type
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        email = cleaned.get("email", "").lower()
        password = cleaned.get("password")
        if email and password:
            try:
                user_obj = User.objects.get(email=email)
            except User.DoesNotExist:
                raise ValidationError("Invalid email or password.")
            if self.expected_user_type and user_obj.user_type != self.expected_user_type:
                if self.expected_user_type == User.UserType.BUSINESS:
                    raise ValidationError("This login is for business accounts only. Please use the consumer login.")
                else:
                    raise ValidationError("This login is for consumer accounts only. Please use the business login.")
            self.user_cache = authenticate(username=user_obj.username, password=password)
            if self.user_cache is None:
                raise ValidationError("Invalid email or password.")
        return cleaned

    def get_user(self):
        return self.user_cache

