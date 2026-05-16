from drf_spectacular.utils import extend_schema, extend_schema_view, inline_serializer
from rest_framework import serializers, status
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .emails import send_otp_email
from .models import EmailOTP, IdentityVerification, User
from .permissions import IsEmailVerified
from .serializers import (
    BusinessSignupSerializer,
    ChangePasswordSerializer,
    ConsumerSignupSerializer,
    DeleteAccountSerializer,
    ForgotPasswordSerializer,
    IdentityVerificationSerializer,
    LoginSerializer,
    ResendOTPSerializer,
    ResetPasswordSerializer,
    UserProfileSerializer,
    VerifyEmailSerializer,
)


def _get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


TokenPairSerializer = inline_serializer(
    "TokenPairResponse",
    fields={
        "refresh": serializers.CharField(),
        "access": serializers.CharField(),
    },
)

MessageSerializer = inline_serializer(
    "AccountMessageResponse",
    fields={"message": serializers.CharField()},
)

SignupResponseSerializer = inline_serializer(
    "SignupResponse",
    fields={
        "message": serializers.CharField(),
        "user": UserProfileSerializer(),
        "tokens": TokenPairSerializer,
    },
)

LoginResponseSerializer = inline_serializer(
    "LoginResponse",
    fields={
        "user": UserProfileSerializer(),
        "tokens": TokenPairSerializer,
    },
)

LogoutRequestSerializer = inline_serializer(
    "LogoutRequest",
    fields={"refresh": serializers.CharField(required=False)},
)

IdentityVerificationStatusSerializer = inline_serializer(
    "IdentityVerificationStatus",
    fields={
        "id_document": serializers.CharField(required=False, allow_null=True),
        "selfie": serializers.CharField(required=False, allow_null=True),
        "status": serializers.CharField(required=False, allow_null=True),
        "submitted_at": serializers.DateTimeField(required=False, allow_null=True),
    },
)


@extend_schema_view(
    post=extend_schema(
        tags=["Auth"],
        summary="Create a consumer account",
        request=ConsumerSignupSerializer,
        responses={201: SignupResponseSerializer},
    )
)
class ConsumerSignupView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ConsumerSignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        otp = EmailOTP.generate(user.email)
        send_otp_email(user.email, otp.code)
        tokens = _get_tokens_for_user(user)
        return Response(
            {
                "message": "Account created. Please verify your email.",
                "user": UserProfileSerializer(user).data,
                "tokens": tokens,
            },
            status=status.HTTP_201_CREATED,
        )


@extend_schema_view(
    post=extend_schema(
        tags=["Auth"],
        summary="Create a business account",
        request=BusinessSignupSerializer,
        responses={201: SignupResponseSerializer},
    )
)
class BusinessSignupView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = BusinessSignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        otp = EmailOTP.generate(user.email)
        send_otp_email(user.email, otp.code)
        tokens = _get_tokens_for_user(user)
        return Response(
            {
                "message": "Business account created. Please verify your email.",
                "user": UserProfileSerializer(user).data,
                "tokens": tokens,
            },
            status=status.HTTP_201_CREATED,
        )


@extend_schema_view(
    post=extend_schema(
        tags=["Auth"],
        summary="Log in and receive JWT tokens",
        request=LoginSerializer,
        responses={200: LoginResponseSerializer},
    )
)
class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        tokens = _get_tokens_for_user(user)
        return Response(
            {
                "user": UserProfileSerializer(user).data,
                "tokens": tokens,
            },
        )


@extend_schema_view(
    post=extend_schema(
        tags=["Auth"],
        summary="Log out and optionally blacklist a refresh token",
        request=LogoutRequestSerializer,
        responses={200: MessageSerializer},
    )
)
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        return Response({"message": "Logged out successfully."})


@extend_schema_view(
    post=extend_schema(
        tags=["Auth"],
        summary="Verify an email address with an OTP code",
        request=VerifyEmailSerializer,
        responses={200: MessageSerializer},
    )
)
class VerifyEmailView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = VerifyEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        otp = serializer.validated_data["otp"]
        otp.is_used = True
        otp.save()
        email = serializer.validated_data["email"]
        try:
            user = User.objects.get(email__iexact=email)
            user.email_verified = True
            user.save()
        except User.DoesNotExist:
            pass
        return Response({"message": "Email verified successfully."})


@extend_schema_view(
    post=extend_schema(
        tags=["Auth"],
        summary="Resend a verification OTP",
        request=ResendOTPSerializer,
        responses={200: MessageSerializer},
    )
)
class ResendOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ResendOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        otp = EmailOTP.generate(email)
        send_otp_email(email, otp.code)
        return Response({"message": "Verification code sent."})


@extend_schema_view(
    post=extend_schema(
        tags=["Auth"],
        summary="Request a password reset OTP",
        request=ForgotPasswordSerializer,
        responses={200: MessageSerializer},
    )
)
class ForgotPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        otp = EmailOTP.generate(email)
        send_otp_email(email, otp.code)
        return Response({"message": "Password reset code sent."})


@extend_schema_view(
    post=extend_schema(
        tags=["Auth"],
        summary="Reset a password with email and OTP",
        request=ResetPasswordSerializer,
        responses={200: MessageSerializer},
    )
)
class ResetPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "Password reset successfully."})


@extend_schema_view(
    get=extend_schema(
        tags=["Auth"],
        summary="Get the current user's profile",
        responses={200: UserProfileSerializer},
    ),
    put=extend_schema(
        tags=["Auth"],
        summary="Replace the current user's profile",
        request=UserProfileSerializer,
        responses={200: UserProfileSerializer},
    ),
    patch=extend_schema(
        tags=["Auth"],
        summary="Partially update the current user's profile",
        request=UserProfileSerializer,
        responses={200: UserProfileSerializer},
    ),
)
class ProfileView(RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserProfileSerializer

    def get_object(self):
        return self.request.user


@extend_schema_view(
    post=extend_schema(
        tags=["Auth"],
        summary="Change the current user's password",
        request=ChangePasswordSerializer,
        responses={200: MessageSerializer},
    )
)
class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated, IsEmailVerified]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save()
        return Response({"message": "Password changed successfully."})


@extend_schema_view(
    post=extend_schema(
        tags=["Auth"],
        summary="Delete the current user's account",
        request=DeleteAccountSerializer,
        responses={200: MessageSerializer},
    )
)
class DeleteAccountView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = DeleteAccountSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        request.user.delete()
        return Response(
            {"message": "Account deleted successfully."},
            status=status.HTTP_200_OK,
        )


@extend_schema_view(
    get=extend_schema(
        tags=["Auth"],
        summary="Get the current user's identity verification submission",
        responses={200: IdentityVerificationStatusSerializer},
    ),
    post=extend_schema(
        tags=["Auth"],
        summary="Submit identity verification documents",
        request=IdentityVerificationSerializer,
        responses={201: MessageSerializer},
    ),
)
class VerifyIdentityView(APIView):
    permission_classes = [IsAuthenticated, IsEmailVerified]

    def get(self, request):
        try:
            verification = request.user.identity_verification
            serializer = IdentityVerificationSerializer(verification)
            return Response(serializer.data)
        except IdentityVerification.DoesNotExist:
            return Response({"status": None})

    def post(self, request):
        existing = getattr(request.user, "identity_verification", None)
        try:
            existing = request.user.identity_verification
            if existing.status in ("PENDING", "APPROVED"):
                return Response(
                    {"message": "Identity verification already submitted."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        except IdentityVerification.DoesNotExist:
            pass

        serializer = IdentityVerificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(
            {"message": "Identity verification submitted."},
            status=status.HTTP_201_CREATED,
        )
