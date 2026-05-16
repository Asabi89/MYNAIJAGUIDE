from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import BusinessProfile, EmailOTP, IdentityVerification, User


class ConsumerSignupSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    password_confirm = serializers.CharField(write_only=True)

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value.lower()

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        validate_password(attrs["password"])
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        email = validated_data.pop("email")
        password = validated_data.pop("password")
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            user_type=User.UserType.CONSUMER,
            **validated_data,
        )
        return user


class BusinessSignupSerializer(ConsumerSignupSerializer):
    company_name = serializers.CharField(max_length=255)
    website = serializers.URLField(required=False, allow_blank=True)
    job_title = serializers.CharField(max_length=100, required=False, allow_blank=True)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        company_name = validated_data.pop("company_name")
        website = validated_data.pop("website", "")
        job_title = validated_data.pop("job_title", "")
        phone = validated_data.pop("phone", "")
        email = validated_data.pop("email")
        password = validated_data.pop("password")

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            user_type=User.UserType.BUSINESS,
            **validated_data,
        )
        BusinessProfile.objects.create(
            user=user,
            company_name=company_name,
            website=website,
            job_title=job_title,
            phone=phone,
        )
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs["email"].lower()
        try:
            user_obj = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid email or password.")
        user = authenticate(
            request=self.context.get("request"),
            username=user_obj.username,
            password=attrs["password"],
        )
        if not user:
            raise serializers.ValidationError("Invalid email or password.")
        attrs["user"] = user
        return attrs


class VerifyEmailSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp_code = serializers.CharField(max_length=6)

    def validate(self, attrs):
        try:
            otp = EmailOTP.objects.filter(
                email__iexact=attrs["email"],
                code=attrs["otp_code"],
                is_used=False,
            ).latest("created_at")
        except EmailOTP.DoesNotExist:
            raise serializers.ValidationError("Invalid OTP code.")
        if otp.is_expired():
            raise serializers.ValidationError("OTP has expired.")
        attrs["otp"] = otp
        return attrs


class ResendOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("No user found with this email.")
        return value


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("No user found with this email.")
        return value


class ResetPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp_code = serializers.CharField(max_length=6)
    new_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        try:
            otp = EmailOTP.objects.filter(
                email__iexact=attrs["email"],
                code=attrs["otp_code"],
                is_used=False,
            ).latest("created_at")
        except EmailOTP.DoesNotExist:
            raise serializers.ValidationError("Invalid OTP code.")
        if otp.is_expired():
            raise serializers.ValidationError("OTP has expired.")
        validate_password(attrs["new_password"])
        attrs["otp"] = otp
        return attrs

    def save(self):
        email = self.validated_data["email"]
        otp = self.validated_data["otp"]
        user = User.objects.get(email__iexact=email)
        user.set_password(self.validated_data["new_password"])
        user.save()
        otp.is_used = True
        otp.save()
        return user


class BusinessProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessProfile
        ref_name = "AccountBusinessProfile"
        fields = ["company_name", "website", "job_title", "phone"]


class UserProfileSerializer(serializers.ModelSerializer):
    business_profile = BusinessProfileSerializer(read_only=True)

    class Meta:
        model = User
        read_only_fields = ["id", "email", "user_type", "is_verified", "email_verified", "date_joined"]
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "user_type",
            "phone",
            "avatar",
            "is_verified",
            "email_verified",
            "country",
            "language",
            "date_joined",
            "business_profile",
        ]


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect.")
        return value

    def validate_new_password(self, value):
        validate_password(value)
        return value


class DeleteAccountSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True)

    def validate_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Incorrect password.")
        return value


class IdentityVerificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = IdentityVerification
        fields = ["id_document", "selfie", "status", "submitted_at"]
        read_only_fields = ["status", "submitted_at"]
