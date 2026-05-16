"""Server-rendered account flows for signup, login, profile, and identity checks."""

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from app.reviews.models import Review

from .emails import send_otp_email
from .forms import BusinessSignupForm, ConsumerSignupForm, LoginForm
from .models import EmailOTP, IdentityVerification


def consumer_signup(request):
    next_url = request.GET.get("next", request.POST.get("next", ""))
    if request.method == "POST":
        form = ConsumerSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            otp = EmailOTP.generate(user.email)
            send_otp_email(user.email, otp.code)
            login(request, user)
            if next_url:
                request.session["signup_next"] = next_url
            return redirect(f"/accounts/verify-email/?email={user.email}")
    else:
        form = ConsumerSignupForm()
    return render(request, "accounts/consumer_signup.html", {"form": form, "next": next_url})


def business_signup(request):
    if request.method == "POST":
        form = BusinessSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            otp = EmailOTP.generate(user.email)
            send_otp_email(user.email, otp.code)
            login(request, user)
            return redirect(f"/accounts/verify-email/?email={user.email}")
    else:
        form = BusinessSignupForm()
    return render(request, "accounts/business_signup.html", {"form": form})


def verify_email(request):
    email = request.GET.get("email") or request.POST.get("email", "")
    error = None

    if request.method == "POST":
        otp_code = request.POST.get("otp_code", "")
        try:
            otp = EmailOTP.objects.filter(
                email=email, is_used=False
            ).latest("created_at")
        except EmailOTP.DoesNotExist:
            otp = None

        if otp and not otp.is_expired() and otp.code == otp_code:
            otp.is_used = True
            otp.save()
            from .models import User
            try:
                user = User.objects.get(email=email)
                user.email_verified = True
                user.save()
            except User.DoesNotExist:
                user = None
            messages.success(request, "Email verified successfully!")
            next_url = request.session.pop("signup_next", None)
            if next_url:
                return redirect(next_url)
            if user and user.user_type == "BUSINESS":
                return redirect("dashboard_overview")
            return redirect("home")
        else:
            error = "Invalid or expired verification code. Please try again."

    return render(request, "accounts/verify_email.html", {"email": email, "error": error})


def resend_otp(request):
    if request.method == "POST":
        email = request.POST.get("email", "")
        if email:
            otp = EmailOTP.generate(email)
            send_otp_email(email, otp.code)
            messages.success(request, "A new verification code has been sent.")
        return redirect(f"/accounts/verify-email/?email={email}")
    return redirect("/")


def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Logged in successfully!")
            next_url = request.GET.get("next")
            if next_url:
                return redirect(next_url)
            if user.user_type == "BUSINESS":
                return redirect("dashboard_overview")
            return redirect("home")
    else:
        form = LoginForm()
    return render(request, "accounts/login.html", {"form": form})


def business_login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Logged in successfully!")
            next_url = request.GET.get("next")
            if next_url:
                return redirect(next_url)

            if user.user_type != "BUSINESS":
                return redirect("home")

            # Prompt business verification if not yet verified
            business = getattr(user, "business", None)
            if business and not business.is_verified:
                messages.info(
                    request,
                    "Verify your business with a professional email to get a verified badge.",
                )
                return redirect("dashboard_verify_business")

            return redirect("dashboard_overview")
    else:
        form = LoginForm()
    return render(request, "accounts/business_login.html", {"form": form})


@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect("/")


@login_required
def force_change_password(request):
    if not request.user.must_change_password:
        return redirect("home")

    error = None
    if request.method == "POST":
        new_password1 = request.POST.get("new_password1", "")
        new_password2 = request.POST.get("new_password2", "")

        if not new_password1 or len(new_password1) < 8:
            error = "Password must be at least 8 characters."
        elif new_password1 != new_password2:
            error = "Passwords do not match."
        else:
            request.user.set_password(new_password1)
            request.user.must_change_password = False
            request.user.save(update_fields=["password", "must_change_password"])
            login(request, request.user)
            messages.success(request, "Password updated successfully! Welcome aboard.")
            if request.user.user_type == "BUSINESS":
                return redirect("dashboard_overview")
            return redirect("home")

    return render(request, "accounts/force_change_password.html", {"error": error})


@login_required
def verify_identity(request):
    existing = IdentityVerification.objects.filter(user=request.user).first()
    if existing and existing.status in ("PENDING", "APPROVED"):
        messages.info(request, "Your identity verification is already submitted.")
        return redirect("settings")

    if request.method == "POST":
        id_doc = request.FILES.get("id_document")
        selfie = request.FILES.get("selfie")
        if id_doc and selfie:
            if existing and existing.status == "REJECTED":
                existing.delete()
            IdentityVerification.objects.create(
                user=request.user,
                id_document=id_doc,
                selfie=selfie,
            )
            messages.success(request, "Identity verification submitted! We'll review it within 1–2 business days.")
            return redirect("settings")
        else:
            messages.error(request, "Please upload both your ID document and a selfie.")

    return render(request, "accounts/verify_identity.html", {"existing": existing})


@login_required
def profile(request):
    if request.method == "POST":
        user = request.user
        user.first_name = request.POST.get("first_name", user.first_name)
        user.last_name = request.POST.get("last_name", user.last_name)
        user.phone = request.POST.get("phone", user.phone)
        if request.FILES.get("avatar"):
            user.avatar = request.FILES["avatar"]
        user.save()
        messages.success(request, "Profile updated successfully!")
        return redirect("profile")

    reviews = Review.objects.filter(author=request.user)
    review_count = reviews.count()

    context = {
        "reviews": reviews[:5],
        "review_count": review_count,
    }
    return render(request, "accounts/profile.html", context)


@login_required
def settings_view(request):
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "update_profile":
            user = request.user
            user.first_name = request.POST.get("first_name", user.first_name)
            user.last_name = request.POST.get("last_name", user.last_name)
            user.phone = request.POST.get("phone", user.phone)
            user.country = request.POST.get("country", user.country)
            user.language = request.POST.get("language", user.language)
            if request.FILES.get("avatar"):
                user.avatar = request.FILES["avatar"]
            user.save()
            messages.success(request, "Profile updated successfully!")

        elif action == "change_password":
            old_password = request.POST.get("old_password", "")
            new_password1 = request.POST.get("new_password1", "")
            new_password2 = request.POST.get("new_password2", "")
            if not request.user.check_password(old_password):
                messages.error(request, "Current password is incorrect.")
            elif new_password1 != new_password2:
                messages.error(request, "New passwords do not match.")
            elif len(new_password1) < 8:
                messages.error(request, "Password must be at least 8 characters.")
            else:
                request.user.set_password(new_password1)
                request.user.save()
                login(request, request.user)
                messages.success(request, "Password changed successfully!")

        elif action == "delete_account":
            password = request.POST.get("password", "")
            if request.user.check_password(password):
                request.user.delete()
                messages.success(request, "Account deleted.")
                return redirect("/")
            else:
                messages.error(request, "Incorrect password.")

        return redirect("settings")

    return render(request, "accounts/settings.html")

