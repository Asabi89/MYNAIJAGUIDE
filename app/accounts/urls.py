from django.urls import path

from .views import (
    business_login_view,
    business_signup,
    consumer_signup,
    force_change_password,
    login_view,
    logout_view,
    profile,
    resend_otp,
    settings_view,
    verify_email,
    verify_identity,
)

urlpatterns = [
    path("login/", login_view, name="login"),
    path("business/login/", business_login_view, name="business_login"),
    path("logout/", logout_view, name="logout"),
    path("signup/", consumer_signup, name="consumer_signup"),
    path("business/signup/", business_signup, name="business_signup"),
    path("verify-email/", verify_email, name="verify_email"),
    path("resend-otp/", resend_otp, name="resend_otp"),
    path("verify-identity/", verify_identity, name="verify_identity"),
    path("change-password/", force_change_password, name="force_change_password"),
    path("profile/", profile, name="profile"),
    path("settings/", settings_view, name="settings"),
]
