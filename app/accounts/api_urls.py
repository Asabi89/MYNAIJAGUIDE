from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .api_views import (
    BusinessSignupView,
    ChangePasswordView,
    ConsumerSignupView,
    DeleteAccountView,
    ForgotPasswordView,
    LoginView,
    LogoutView,
    ProfileView,
    ResendOTPView,
    ResetPasswordView,
    VerifyEmailView,
    VerifyIdentityView,
)

urlpatterns = [
    # Auth
    path("signup/consumer/", ConsumerSignupView.as_view(), name="api_consumer_signup"),
    path("signup/business/", BusinessSignupView.as_view(), name="api_business_signup"),
    path("login/", LoginView.as_view(), name="api_login"),
    path("logout/", LogoutView.as_view(), name="api_logout"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # Email verification
    path("verify-email/", VerifyEmailView.as_view(), name="api_verify_email"),
    path("resend-otp/", ResendOTPView.as_view(), name="api_resend_otp"),
    # Password
    path("forgot-password/", ForgotPasswordView.as_view(), name="api_forgot_password"),
    path("reset-password/", ResetPasswordView.as_view(), name="api_reset_password"),
    path("change-password/", ChangePasswordView.as_view(), name="api_change_password"),
    # Profile
    path("profile/", ProfileView.as_view(), name="api_profile"),
    path("delete-account/", DeleteAccountView.as_view(), name="api_delete_account"),
    path("verify-identity/", VerifyIdentityView.as_view(), name="api_verify_identity"),
]
