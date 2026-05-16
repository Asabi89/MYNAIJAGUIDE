"""Business-facing pages for the public landing page and owner dashboard tools."""

import json
import re

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from app.accounts.emails import send_team_invite_email
from app.reviews.emails import notify_invitation_sent, notify_reply_received
from app.reviews.models import Review, ReviewInvitation, ReviewLink, ReviewReply
from app.subscriptions.models import Plan, Subscription

from .decorators import business_required, plan_required, role_required
from app.pages.models import Partner, Testimonial

from .models import Business, Category, TeamMember


def landing(request):
    total_businesses = Business.objects.count()
    total_reviews = Review.objects.count()
    claimed_businesses = Business.objects.filter(claimed_by__isnull=False).count()
    avg_satisfaction = Review.objects.aggregate(avg=Avg("rating"))["avg"] or 0
    satisfaction_pct = round((avg_satisfaction / 5) * 100) if avg_satisfaction else 0

    plans = Plan.objects.filter(is_active=True).order_by("sort_order")
    partners = Partner.objects.filter(is_active=True)
    testimonials = Testimonial.objects.filter(is_active=True)

    context = {
        "total_businesses": total_businesses,
        "total_reviews": total_reviews,
        "claimed_businesses": claimed_businesses,
        "satisfaction_pct": satisfaction_pct,
        "plans": plans,
        "partners": partners,
        "testimonials": testimonials,
    }
    return render(request, "business/landing.html", context)


def business_detail(request, slug):
    from app.pages.models import SiteSettings

    biz = get_object_or_404(Business, slug=slug)
    all_reviews = biz.reviews.select_related("reply", "author__identity_verification").prefetch_related("images")

    site = SiteSettings.load()
    if site.review_moderation_enabled:
        reviews = all_reviews.filter(is_approved=True)
    else:
        reviews = all_reviews

    avg_rating = reviews.aggregate(avg=Avg("rating"))["avg"] or 0

    # Rating distribution
    rating_counts = {i: 0 for i in range(1, 6)}
    for entry in reviews.values("rating").annotate(count=Count("id")):
        rating_counts[entry["rating"]] = entry["count"]

    review_count = reviews.count()

    # Build list for template: [(star, count, percentage), ...] from 5 to 1
    rating_bars = []
    for star in range(5, 0, -1):
        count = rating_counts[star]
        pct = round(count / review_count * 100) if review_count else 0
        rating_bars.append({"star": star, "count": count, "pct": pct})

    # Similar businesses in the same category (use real review counts)
    similar = Business.objects.none()
    if biz.category:
        similar = (
            Business.objects.filter(category=biz.category)
            .exclude(pk=biz.pk)
            .annotate(
                real_review_count=Count("reviews"),
                real_avg_rating=Avg("reviews__rating"),
            )
            .order_by("-real_avg_rating", "-real_review_count")[:3]
        )

    context = {
        "business": biz,
        "reviews": reviews,
        "avg_rating": round(avg_rating, 1),
        "review_count": review_count,
        "rating_bars": rating_bars,
        "similar_businesses": similar,
    }
    return render(request, "business/business-detail.html", context)


def _get_user_business(user):
    """Get the Business listing owned by this user, or their team's business."""
    try:
        return user.business
    except Business.DoesNotExist:
        pass
    # Check if user is an active team member
    membership = TeamMember.objects.filter(
        user=user, status=TeamMember.Status.ACTIVE
    ).select_related("business").first()
    if membership:
        return membership.business
    return None


@business_required
def dashboard_overview(request):
    user = request.user
    biz = _get_user_business(user)
    now = timezone.now()
    thirty_days_ago = now - timezone.timedelta(days=30)

    if biz:
        reviews = Review.objects.filter(business=biz)
    else:
        reviews = Review.objects.none()

    recent_reviews = reviews.filter(created_at__gte=thirty_days_ago)

    total_reviews = reviews.count()
    avg_rating = reviews.aggregate(avg=Avg("rating"))["avg"] or 0
    recent_count = recent_reviews.count()

    # Rating distribution
    rating_dist = {i: 0 for i in range(1, 6)}
    for entry in reviews.values("rating").annotate(count=Count("id")):
        rating_dist[entry["rating"]] = entry["count"]

    # Recent reviews list (last 5)
    latest_reviews = reviews.select_related("reply")[:5]

    # Pending replies
    unreplied_count = reviews.filter(reply__isnull=True).count()

    # Invitations stats
    if biz:
        invitations = ReviewInvitation.objects.filter(business=biz)
    else:
        invitations = ReviewInvitation.objects.none()
    invites_sent = invitations.filter(status__in=["SENT", "OPENED", "COMPLETED"]).count()
    invites_completed = invitations.filter(status="COMPLETED").count()

    # Monthly reviews data for bar chart (last 6 months)
    monthly_data = []
    month_labels = []
    for i in range(5, -1, -1):
        month_start = (now.replace(day=1) - timezone.timedelta(days=i * 30)).replace(day=1)
        if i > 0:
            month_end = (now.replace(day=1) - timezone.timedelta(days=(i - 1) * 30)).replace(day=1)
        else:
            month_end = now
        count = reviews.filter(created_at__gte=month_start, created_at__lt=month_end).count()
        monthly_data.append(count)
        month_labels.append(month_start.strftime("%b"))

    # Sentiment breakdown for donut chart
    positive_count = reviews.filter(rating__gte=4).count()
    neutral_count = reviews.filter(rating=3).count()
    negative_count = reviews.filter(rating__lte=2).count()

    # Time-based greeting
    hour = now.hour
    if hour < 12:
        greeting = "morning"
    elif hour < 17:
        greeting = "afternoon"
    else:
        greeting = "evening"

    context = {
        "greeting": greeting,
        "business": biz,
        "total_reviews": total_reviews,
        "avg_rating": round(avg_rating, 1),
        "recent_count": recent_count,
        "rating_dist": rating_dist,
        "rating_dist_json": json.dumps(rating_dist),
        "latest_reviews": latest_reviews,
        "unreplied_count": unreplied_count,
        "invites_sent": invites_sent,
        "invites_completed": invites_completed,
        "monthly_data_json": json.dumps(monthly_data),
        "month_labels_json": json.dumps(month_labels),
        "positive_count": positive_count,
        "neutral_count": neutral_count,
        "negative_count": negative_count,
    }
    return render(request, "dashboard/overview.html", context)


def _get_user_role(user, biz):
    """Return the user's role: OWNER, ADMIN, MANAGER, or VIEWER."""
    if biz and biz.claimed_by == user:
        return "OWNER"
    membership = TeamMember.objects.filter(
        user=user, status=TeamMember.Status.ACTIVE, business=biz
    ).first()
    return membership.role if membership else None


@business_required
def dashboard_reviews(request):
    biz = _get_user_business(request.user)

    if request.method == "POST":
        # Viewers cannot modify anything
        user_role = _get_user_role(request.user, biz)
        if user_role == "VIEWER":
            messages.error(request, "You don't have permission to perform this action.")
            return redirect("dashboard_reviews")

        action = request.POST.get("action", "reply")
        review_id = request.POST.get("review_id")

        review = Review.objects.filter(id=review_id, business=biz).first()
        if not review:
            messages.error(request, "Review not found.")
            return redirect("dashboard_reviews")

        # Approve / reject actions
        if action == "approve":
            review.is_approved = True
            review.is_rejected = False
            review.save(update_fields=["is_approved", "is_rejected"])
            messages.success(request, "Review approved and now visible to everyone.")
            return redirect("dashboard_reviews")
        elif action == "reject":
            review.is_approved = False
            review.is_rejected = True
            review.save(update_fields=["is_approved", "is_rejected"])
            messages.success(request, "Review hidden from public view.")
            return redirect("dashboard_reviews")

        # Reply action
        reply_content = request.POST.get("reply_content", "").strip()

        if not reply_content:
            messages.error(request, "Reply content cannot be empty.")
            return redirect("dashboard_reviews")

        if hasattr(review, "reply"):
            messages.error(request, "You have already replied to this review.")
            return redirect("dashboard_reviews")

        # Check plan limit (use owner's subscription)
        owner_sub = getattr(biz.claimed_by, "subscription", None) if biz and biz.claimed_by else None
        limit = owner_sub.plan.review_replies_per_month if owner_sub else 5
        if limit != -1:
            month_start = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            replies_this_month = ReviewReply.objects.filter(
                user=request.user, created_at__gte=month_start
            ).count()
            if replies_this_month >= limit:
                messages.error(
                    request,
                    f"You've reached your monthly limit of {limit} review replies. "
                    "Upgrade your plan for more.",
                )
                return redirect("dashboard_reviews")

        reply = ReviewReply.objects.create(
            review=review, user=request.user, content=reply_content
        )
        notify_reply_received(reply)
        messages.success(request, "Your reply has been posted successfully.")
        return redirect(f"{request.path}#review-{review.id}")

    if biz:
        all_reviews = Review.objects.filter(business=biz).select_related("reply", "author__identity_verification")
    else:
        all_reviews = Review.objects.none()

    reviews = all_reviews

    filter_rating = request.GET.get("rating")
    filter_status = request.GET.get("status")

    if filter_rating:
        reviews = reviews.filter(rating=int(filter_rating))
    if filter_status == "replied":
        reviews = reviews.filter(reply__isnull=False)
    elif filter_status == "unreplied":
        reviews = reviews.filter(reply__isnull=True)
    elif filter_status == "pending":
        reviews = reviews.filter(is_approved=False, is_rejected=False)
    elif filter_status == "rejected":
        reviews = reviews.filter(is_rejected=True)

    # Stats for header
    total = all_reviews.count()
    avg_rating = all_reviews.aggregate(avg=Avg("rating"))["avg"] or 0
    replied_count = all_reviews.filter(reply__isnull=False).count()
    unreplied_count = all_reviews.filter(reply__isnull=True).count()
    pending_approval_count = all_reviews.filter(is_approved=False, is_rejected=False).count()

    # Example reviews if no real reviews exist
    use_examples = total == 0
    example_reviews = []
    if use_examples:
        example_reviews = [
            {
                "author_name": "Sarah Mitchell",
                "rating": 5,
                "title": "Best service I've found!",
                "content": "I've been a customer for over a year now. The quality of service is always consistent, and the staff are incredibly friendly. I recommend this business to everyone I know. Keep up the amazing work!",
                "is_verified": False,
                "created_at": "2 days",
                "has_reply": True,
                "reply_content": "Thank you so much, Sarah! We really appreciate your loyalty and kind words. Looking forward to serving you for many more years!",
            },
            {
                "author_name": "James Chen",
                "rating": 4,
                "title": "Great experience overall",
                "content": "Very professional team and excellent results. The only reason I'm not giving 5 stars is that the wait time was a bit long. But the actual service was top-notch. Will definitely come back.",
                "is_verified": False,
                "created_at": "5 days",
                "has_reply": False,
                "reply_content": "",
            },
            {
                "author_name": "Maria Santos",
                "rating": 5,
                "title": "Absolutely wonderful!",
                "content": "From start to finish, the experience was seamless. I was kept informed at every stage and the final result exceeded my expectations. This is a business that truly cares about its customers.",
                "is_verified": False,
                "created_at": "1 week",
                "has_reply": True,
                "reply_content": "We're thrilled to hear that, Maria! Your satisfaction is our top priority. Thank you for choosing us!",
            },
            {
                "author_name": "David Okonkwo",
                "rating": 3,
                "title": "Decent but room for improvement",
                "content": "The service was okay. Nothing spectacular, but nothing terrible either. I think they could improve their communication — I had to follow up multiple times to get updates on my order.",
                "is_verified": False,
                "created_at": "2 weeks",
                "has_reply": False,
                "reply_content": "",
            },
            {
                "author_name": "Emma Thompson",
                "rating": 5,
                "title": "My go-to business!",
                "content": "I've tried many similar services and nothing comes close. The attention to detail, the customer service, and the competitive pricing make this an easy 5-star review. Highly recommended!",
                "is_verified": False,
                "created_at": "3 weeks",
                "has_reply": False,
                "reply_content": "",
            },
        ]

    from app.pages.models import SiteSettings
    site = SiteSettings.load()

    context = {
        "reviews": reviews[:50],
        "filter_rating": filter_rating,
        "filter_status": filter_status,
        "total_reviews": total,
        "avg_rating": round(avg_rating, 1),
        "replied_count": replied_count,
        "unreplied_count": unreplied_count,
        "pending_approval_count": pending_approval_count,
        "moderation_enabled": site.review_moderation_enabled,
        "use_examples": use_examples,
        "example_reviews": example_reviews,
    }
    return render(request, "dashboard/reviews.html", context)


@business_required
@role_required("ADMIN", "MANAGER")
@plan_required(Plan.Tier.PRO)
def dashboard_get_reviews(request):
    biz = _get_user_business(request.user)

    if request.method == "POST" and biz:
        raw = request.POST.get("emails", "")
        email_re = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
        emails = []
        seen = set()
        for line in raw.splitlines():
            email = line.strip().lower()
            if email and email_re.match(email) and email not in seen:
                seen.add(email)
                emails.append(email)
        emails = emails[:50]

        if not emails:
            messages.error(request, "Please enter at least one valid email address.")
            return redirect("dashboard_get_reviews")

        owner_sub = getattr(biz.claimed_by, "subscription", None) if biz.claimed_by else None
        if not owner_sub:
            messages.error(request, "Upgrade to Pro to send email invitations.")
            return redirect("dashboard_get_reviews")

        plan = owner_sub.plan
        limit = plan.email_invites_per_month

        if limit == 0:
            messages.error(request, "Your plan does not include email invitations.")
            return redirect("dashboard_get_reviews")

        now = timezone.now()
        sent_this_month = ReviewInvitation.objects.filter(
            business=biz,
            status=ReviewInvitation.Status.SENT,
            sent_at__year=now.year,
            sent_at__month=now.month,
        ).count()

        if limit != -1:
            remaining = max(limit - sent_this_month, 0)
            if remaining == 0:
                messages.error(
                    request,
                    "You've reached your monthly limit of "
                    f"{limit} email invitation(s).",
                )
                return redirect("dashboard_get_reviews")
            emails = emails[:remaining]

        count = 0

        for email in emails:
            invitation = ReviewInvitation(
                business=biz,
                customer_email=email,
                status=ReviewInvitation.Status.SENT,
                sent_at=now,
            )
            invitation.save()

            notify_invitation_sent(invitation)
            count += 1

        messages.success(request, f"Sent {count} invitation(s) successfully!")
        return redirect("dashboard_get_reviews")

    if biz:
        invitations = ReviewInvitation.objects.filter(business=biz)[:50]
        review_link, _ = ReviewLink.objects.get_or_create(
            business=biz,
            defaults={"slug": biz.name.lower().replace(" ", "-")[:50]},
        )
    else:
        invitations = ReviewInvitation.objects.none()
        review_link = None

    # Compute remaining invites for display (use owner's subscription)
    owner_sub = getattr(biz.claimed_by, "subscription", None) if biz and biz.claimed_by else None
    if owner_sub:
        limit = owner_sub.plan.email_invites_per_month
        if limit == -1:
            remaining_invites = -1  # unlimited
        elif limit == 0:
            remaining_invites = 0
        else:
            now = timezone.now()
            sent_this_month = ReviewInvitation.objects.filter(
                business=biz,
                status=ReviewInvitation.Status.SENT,
                sent_at__year=now.year,
                sent_at__month=now.month,
            ).count() if biz else 0
            remaining_invites = max(limit - sent_this_month, 0)
    else:
        remaining_invites = 0

    context = {
        "invitations": invitations,
        "review_link": review_link,
        "remaining_invites": remaining_invites,
        "upgrade_required": getattr(request, "upgrade_required", False),
    }
    return render(request, "dashboard/get_reviews.html", context)


@business_required
@plan_required(Plan.Tier.PRO)
def dashboard_analytics(request):
    user = request.user
    biz = _get_user_business(user)
    now = timezone.now()
    thirty_days_ago = now - timezone.timedelta(days=30)
    sixty_days_ago = now - timezone.timedelta(days=60)

    if biz:
        reviews = Review.objects.filter(business=biz)
    else:
        reviews = Review.objects.none()

    recent_reviews = reviews.filter(created_at__gte=thirty_days_ago)
    prev_reviews = reviews.filter(created_at__gte=sixty_days_ago, created_at__lt=thirty_days_ago)

    total_reviews = reviews.count()
    avg_rating = reviews.aggregate(avg=Avg("rating"))["avg"] or 0
    recent_count = recent_reviews.count()
    prev_count = prev_reviews.count()

    # Response rate
    replied_count = reviews.filter(reply__isnull=False).count()
    unreplied_count = reviews.filter(reply__isnull=True).count()
    response_rate = round((replied_count / total_reviews * 100) if total_reviews > 0 else 0, 1)

    # Sentiment
    positive_count = reviews.filter(rating__gte=4).count()
    neutral_count = reviews.filter(rating=3).count()
    negative_count = reviews.filter(rating__lte=2).count()

    # Rating distribution
    rating_dist = {i: 0 for i in range(1, 6)}
    for entry in reviews.values("rating").annotate(count=Count("id")):
        rating_dist[entry["rating"]] = entry["count"]

    # Monthly review volume + avg rating (last 12 months)
    monthly_volume = []
    monthly_ratings = []
    month_labels = []
    for i in range(11, -1, -1):
        month_start = (now.replace(day=1) - timezone.timedelta(days=i * 30)).replace(day=1)
        if i > 0:
            month_end = (now.replace(day=1) - timezone.timedelta(days=(i - 1) * 30)).replace(day=1)
        else:
            month_end = now
        m_reviews = reviews.filter(created_at__gte=month_start, created_at__lt=month_end)
        m_count = m_reviews.count()
        m_avg = m_reviews.aggregate(avg=Avg("rating"))["avg"] or 0
        monthly_volume.append(m_count)
        monthly_ratings.append(round(m_avg, 1))
        month_labels.append(month_start.strftime("%b"))

    # Weekly volume (last 8 weeks)
    weekly_volume = []
    week_labels = []
    for i in range(7, -1, -1):
        week_start = now - timezone.timedelta(weeks=i + 1)
        week_end = now - timezone.timedelta(weeks=i)
        w_count = reviews.filter(created_at__gte=week_start, created_at__lt=week_end).count()
        weekly_volume.append(w_count)
        week_labels.append(week_start.strftime("%d %b"))

    # Invitation funnel
    if biz:
        invitations = ReviewInvitation.objects.filter(business=biz)
    else:
        invitations = ReviewInvitation.objects.none()
    invites_sent = invitations.filter(status__in=["SENT", "OPENED", "COMPLETED"]).count()
    invites_opened = invitations.filter(status__in=["OPENED", "COMPLETED"]).count()
    invites_completed = invitations.filter(status="COMPLETED").count()

    # Recent 30d vs prev 30d deltas
    review_delta = recent_count - prev_count

    prev_avg = prev_reviews.aggregate(avg=Avg("rating"))["avg"] or 0
    rating_delta = round(avg_rating - prev_avg, 1)

    # Top keywords (simple word frequency from recent reviews)
    from collections import Counter
    stop_words = {"the", "a", "an", "is", "was", "are", "were", "and", "or", "but", "in", "on", "at", "to", "for",
                  "of", "with", "by", "from", "it", "this", "that", "i", "we", "they", "my", "your", "very", "so",
                  "too", "not", "no", "been", "have", "has", "had", "will", "would", "could", "should", "do", "did",
                  "be", "am", "me", "you", "he", "she", "his", "her", "our", "them", "their", "its", "just", "also",
                  "about", "up", "out", "if", "all", "can", "get", "got", "more", "than", "when", "what", "which",
                  "how", "there", "here", "really", "much", "as", "well"}
    word_counts = Counter()
    for r in reviews.values_list("content", flat=True)[:200]:
        words = r.lower().split()
        for w in words:
            cleaned = "".join(c for c in w if c.isalpha())
            if len(cleaned) > 2 and cleaned not in stop_words:
                word_counts[cleaned] += 1
    top_keywords = [{"word": word, "count": count} for word, count in word_counts.most_common(8)]

    context = {
        "total_reviews": total_reviews,
        "avg_rating": round(avg_rating, 1),
        "recent_count": recent_count,
        "response_rate": response_rate,
        "replied_count": replied_count,
        "unreplied_count": unreplied_count,
        "positive_count": positive_count,
        "neutral_count": neutral_count,
        "negative_count": negative_count,
        "rating_dist": rating_dist,
        "rating_dist_json": json.dumps(rating_dist),
        "monthly_volume_json": json.dumps(monthly_volume),
        "monthly_ratings_json": json.dumps(monthly_ratings),
        "month_labels_json": json.dumps(month_labels),
        "weekly_volume_json": json.dumps(weekly_volume),
        "week_labels_json": json.dumps(week_labels),
        "invites_sent": invites_sent,
        "invites_opened": invites_opened,
        "invites_completed": invites_completed,
        "review_delta": review_delta,
        "rating_delta": rating_delta,
        "top_keywords_json": json.dumps(top_keywords),
        "upgrade_required": getattr(request, "upgrade_required", False),
    }
    return render(request, "dashboard/analytics.html", context)


@business_required
@role_required("ADMIN")
def dashboard_profile(request):
    profile = request.user.business_profile
    biz = _get_user_business(request.user)

    if request.method == "POST":
        old_name = biz.name

        biz.name = request.POST.get("name", biz.name).strip()
        biz.description = request.POST.get("description", biz.description).strip()
        biz.address = request.POST.get("address", biz.address).strip()
        biz.city = request.POST.get("city", biz.city).strip()
        biz.state = request.POST.get("state", biz.state).strip()
        biz.phone = request.POST.get("phone", biz.phone).strip()
        biz.email = request.POST.get("email", biz.email).strip()
        biz.website = request.POST.get("website", biz.website).strip()

        category_id = request.POST.get("category")
        if category_id:
            biz.category = Category.objects.filter(pk=category_id, is_active=True).first()
        else:
            biz.category = None

        if "logo" in request.FILES:
            biz.logo = request.FILES["logo"]
        if "cover_image" in request.FILES:
            biz.cover_image = request.FILES["cover_image"]

        if biz.name != old_name:
            biz.slug = ""  # Reset so save() auto-generates a new one

        biz.save()

        profile.company_name = biz.name
        profile.save(update_fields=["company_name"])

        messages.success(request, "Business profile updated successfully.")
        return redirect("dashboard_profile")

    editing = request.GET.get("edit") == "1"
    categories = Category.objects.filter(is_active=True)
    context = {"profile": profile, "business": biz, "categories": categories, "editing": editing}
    return render(request, "dashboard/profile.html", context)


@business_required
@role_required("ADMIN")
def dashboard_settings(request):
    biz = _get_user_business(request.user)

    if request.method == "POST":
        section = request.POST.get("section")

        if section == "notifications":
            biz.notify_new_review = "notify_new_review" in request.POST
            biz.notify_new_invitation = "notify_new_invitation" in request.POST
            biz.notify_weekly_digest = "notify_weekly_digest" in request.POST
            biz.save(update_fields=[
                "notify_new_review", "notify_new_invitation", "notify_weekly_digest",
            ])
            messages.success(request, "Notification preferences updated.")

        elif section == "auto_reply":
            biz.auto_reply_enabled = "auto_reply_enabled" in request.POST
            biz.auto_reply_message = request.POST.get("auto_reply_message", "").strip()
            biz.save(update_fields=["auto_reply_enabled", "auto_reply_message"])
            messages.success(request, "Auto-reply settings updated.")

        return redirect("dashboard_settings")

    context = {
        "business": biz,
    }
    return render(request, "dashboard/settings.html", context)


@business_required
@role_required("ADMIN")
def dashboard_verify_business(request):
    from app.accounts.emails import send_otp_email
    from app.accounts.models import EmailOTP

    biz = _get_user_business(request.user)
    if not biz:
        return redirect("dashboard_overview")

    # "Use a different email" link clears the pending state
    if request.GET.get("reset"):
        request.session.pop("biz_verify_email", None)
        return redirect("dashboard_verify_business")

    pending_email = request.session.get("biz_verify_email", "")

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "send_code":
            email = request.POST.get("business_email", "").strip().lower()
            if not email or "@" not in email:
                messages.error(request, "Please enter a valid email address.")
                return redirect("dashboard_verify_business")

            # Block free email providers
            free_domains = [
                "gmail.com", "yahoo.com", "hotmail.com", "outlook.com",
                "aol.com", "mail.com", "ymail.com", "live.com",
            ]
            domain = email.split("@")[-1]
            if domain in free_domains:
                messages.error(
                    request,
                    "Please use a professional business email (e.g. you@yourbusiness.com), "
                    "not a free email provider.",
                )
                return redirect("dashboard_verify_business")

            otp = EmailOTP.generate(email)
            send_otp_email(email, otp.code)
            request.session["biz_verify_email"] = email
            messages.success(request, f"Verification code sent to {email}.")
            return redirect("dashboard_verify_business")

        if action == "verify_code":
            otp_code = request.POST.get("otp_code", "").strip()
            email = pending_email

            if not email:
                messages.error(request, "Session expired. Please enter your email again.")
                return redirect("dashboard_verify_business")

            try:
                otp = EmailOTP.objects.filter(
                    email=email, is_used=False
                ).latest("created_at")
            except EmailOTP.DoesNotExist:
                otp = None

            if otp and not otp.is_expired() and otp.code == otp_code:
                otp.is_used = True
                otp.save()
                biz.email = email
                biz.is_verified = True
                biz.save(update_fields=["email", "is_verified"])
                request.session.pop("biz_verify_email", None)
                messages.success(request, "Your business has been verified!")
                return redirect("dashboard_verify_business")
            else:
                messages.error(request, "Invalid or expired code. Please try again.")
                return redirect("dashboard_verify_business")

    context = {
        "business": biz,
        "pending_email": pending_email,
    }
    return render(request, "dashboard/verify_business.html", context)


@business_required
@role_required("ADMIN", "MANAGER")
@plan_required(Plan.Tier.PRO)
def dashboard_widgets(request):
    biz = _get_user_business(request.user)

    if biz:
        review_link, _ = ReviewLink.objects.get_or_create(
            business=biz,
            defaults={"slug": biz.name.lower().replace(" ", "-")[:50]},
        )
        reviews = Review.objects.filter(business=biz)
    else:
        review_link = None
        reviews = Review.objects.none()

    total_reviews = reviews.count()
    avg_rating = reviews.aggregate(avg=Avg("rating"))["avg"] or 0
    latest_reviews = list(
        reviews.values("author_name", "rating", "content", "created_at")[:20]
    )

    # Serialize reviews for JS widget preview
    reviews_json = json.dumps([
        {
            "name": r["author_name"] or "Anonymous",
            "rating": r["rating"],
            "text": r["content"][:120],
            "date": r["created_at"].strftime("%b %d, %Y") if r["created_at"] else "",
        }
        for r in latest_reviews
    ])

    context = {
        "review_link": review_link,
        "total_reviews": total_reviews,
        "avg_rating": round(avg_rating, 1),
        "latest_reviews": latest_reviews,
        "reviews_json": reviews_json,
        "upgrade_required": getattr(request, "upgrade_required", False),
    }
    return render(request, "dashboard/widgets.html", context)


@business_required
@role_required("ADMIN")
def dashboard_manage_plan(request):
    if request.method == "POST":
        plan_id = request.POST.get("plan_id")
        billing = request.POST.get("billing", "monthly")
        is_yearly = billing == "yearly"

        plan = get_object_or_404(Plan, pk=plan_id, is_active=True)
        subscription = getattr(request.user, "subscription", None)

        if plan.tier == Plan.Tier.FREE:
            if subscription:
                subscription.plan = plan
                subscription.is_yearly = False
                subscription.status = Subscription.Status.ACTIVE
                subscription.current_period_end = None
                subscription.cancelled_at = timezone.now()
                subscription.save()
            messages.success(request, "Downgraded to Free.")
        else:
            period_days = 365 if is_yearly else 30
            period_end = timezone.now() + timezone.timedelta(days=period_days)

            if subscription:
                subscription.plan = plan
                subscription.is_yearly = is_yearly
                subscription.status = Subscription.Status.ACTIVE
                subscription.current_period_end = period_end
                subscription.cancelled_at = None
                subscription.save()
            else:
                Subscription.objects.create(
                    user=request.user,
                    plan=plan,
                    is_yearly=is_yearly,
                    status=Subscription.Status.ACTIVE,
                    current_period_end=period_end,
                )
            messages.success(request, f"Upgraded to {plan.name}!")

        return redirect("dashboard_manage_plan")

    plans = Plan.objects.filter(is_active=True)
    subscription = getattr(request.user, "subscription", None)
    current_tier = subscription.plan.tier if subscription else Plan.Tier.FREE

    context = {
        "plans": plans,
        "current_tier": current_tier,
        "subscription": subscription,
    }
    return render(request, "dashboard/manage_plan.html", context)


@business_required
def dashboard_team(request):
    biz = _get_user_business(request.user)
    if not biz:
        return redirect("dashboard_overview")

    # Determine user's role: owner or team member role
    is_owner = biz.claimed_by == request.user
    team_membership = biz.team_members.filter(user=request.user, status=TeamMember.Status.ACTIVE).first()
    user_role = "OWNER" if is_owner else (team_membership.role if team_membership else None)

    can_invite = user_role in ("OWNER", "ADMIN")
    can_remove = user_role in ("OWNER", "ADMIN")
    can_change_role = user_role == "OWNER"

    # Check team member limit from plan (use owner's subscription)
    owner_sub = getattr(biz.claimed_by, "subscription", None) if biz.claimed_by else None
    team_limit = owner_sub.plan.team_members if owner_sub else 1

    if request.method == "POST":
        action = request.POST.get("action", "invite")

        if action == "remove" and can_remove:
            member_id = request.POST.get("member_id")
            member = biz.team_members.filter(id=member_id).first()
            if member:
                member.delete()
                messages.success(request, f"Removed {member.email} from the team.")
            return redirect("dashboard_team")

        if action == "update_role" and can_change_role:
            member_id = request.POST.get("member_id")
            new_role = request.POST.get("role", "VIEWER")
            member = biz.team_members.filter(id=member_id).first()
            if member and new_role in dict(TeamMember.Role.choices):
                member.role = new_role
                member.save(update_fields=["role"])
                messages.success(request, f"Updated {member.email}'s role to {member.get_role_display()}.")
            return redirect("dashboard_team")

        if action == "resend" and can_invite:
            member_id = request.POST.get("member_id")
            member = biz.team_members.filter(id=member_id, status=TeamMember.Status.PENDING).first()
            if member:
                from app.accounts.models import User
                from django.utils.crypto import get_random_string

                temp_password = get_random_string(10)
                user_obj = User.objects.filter(email=member.email).first()
                if user_obj:
                    user_obj.set_password(temp_password)
                    user_obj.must_change_password = True
                    user_obj.save(update_fields=["password", "must_change_password"])

                from django.urls import reverse
                accept_url = request.build_absolute_uri(reverse("team_accept_invite", args=[member.token]))
                send_team_invite_email(member, temp_password, accept_url)
                messages.success(request, f"Invitation resent to {member.email}.")
            return redirect("dashboard_team")

        # Invite action
        if can_invite:
            email = request.POST.get("email", "").strip().lower()
            name = request.POST.get("name", "").strip()
            role = request.POST.get("role", "VIEWER")

            if not email or "@" not in email:
                messages.error(request, "Please enter a valid email address.")
                return redirect("dashboard_team")

            if role not in dict(TeamMember.Role.choices):
                role = "VIEWER"

            # Check limit
            active_count = biz.team_members.exclude(status="REVOKED").count()
            if team_limit != -1 and active_count >= team_limit:
                messages.error(
                    request,
                    f"Your plan allows {team_limit} team member(s). Upgrade to add more."
                )
                return redirect("dashboard_team")

            # Check duplicate
            if biz.team_members.filter(email=email).exists():
                messages.error(request, f"{email} is already on your team.")
                return redirect("dashboard_team")

            # Create or get user account with temp password
            from app.accounts.models import User
            from django.utils.crypto import get_random_string

            temp_password = get_random_string(10)
            user_obj = User.objects.filter(email=email).first()
            if not user_obj:
                user_obj = User.objects.create_user(
                    username=email,
                    email=email,
                    first_name=name.split()[0] if name else "",
                    last_name=" ".join(name.split()[1:]) if name and len(name.split()) > 1 else "",
                    password=temp_password,
                    user_type=User.UserType.BUSINESS,
                    must_change_password=True,
                )
            else:
                # Existing user — set temp password, flag, and ensure business type
                user_obj.set_password(temp_password)
                user_obj.must_change_password = True
                user_obj.user_type = User.UserType.BUSINESS
                user_obj.save(update_fields=["password", "must_change_password", "user_type"])

            member = TeamMember.objects.create(
                business=biz,
                email=email,
                name=name,
                role=role,
                invited_by=request.user,
                user=user_obj,
            )

            from django.urls import reverse
            accept_url = request.build_absolute_uri(reverse("team_accept_invite", args=[member.token]))
            send_team_invite_email(member, temp_password, accept_url)
            messages.success(request, f"Invitation sent to {email}.")
        else:
            messages.error(request, "You don't have permission to invite team members.")

        return redirect("dashboard_team")

    members = biz.team_members.all()
    active_count = members.exclude(status="REVOKED").count()

    context = {
        "members": members,
        "team_limit": team_limit,
        "active_count": active_count,
        "roles": TeamMember.Role.choices,
        "is_owner": is_owner,
        "user_role": user_role,
        "can_invite": can_invite,
        "can_remove": can_remove,
        "can_change_role": can_change_role,
    }
    return render(request, "dashboard/team.html", context)


def team_accept_invite(request, token):
    from django.contrib.auth import login

    member = get_object_or_404(TeamMember, token=token, status=TeamMember.Status.PENDING)

    # Log in the invited user
    if member.user:
        login(request, member.user)
    else:
        messages.error(request, "No account found for this invitation.")
        return redirect("login")

    member.status = TeamMember.Status.ACTIVE
    member.accepted_at = timezone.now()
    member.save(update_fields=["status", "accepted_at"])

    messages.success(request, f"You've joined {member.business.name}'s team as {member.get_role_display()}.")

    if member.user.must_change_password:
        return redirect("force_change_password")

    return redirect("home")


@business_required
@role_required("ADMIN", "MANAGER")
@plan_required(Plan.Tier.PRO)
def dashboard_qr_code(request):
    """QR code customization page with live preview and PNG download."""
    biz = _get_user_business(request.user)
    if not biz:
        return redirect("dashboard_overview")

    review_link, _ = ReviewLink.objects.get_or_create(
        business=biz,
        defaults={"slug": biz.name.lower().replace(" ", "-")[:50]},
    )

    review_url = request.build_absolute_uri(f"/r/{review_link.slug}/")

    if request.method == "POST":
        import qrcode
        from io import BytesIO

        fg_color = request.POST.get("fg_color", "#1e293b")
        bg_color = request.POST.get("bg_color", "#ffffff")
        box_size = int(request.POST.get("box_size", 10))
        border = int(request.POST.get("border", 4))

        box_size = max(5, min(20, box_size))
        border = max(1, min(8, border))

        qr = qrcode.QRCode(version=1, box_size=box_size, border=border)
        qr.add_data(review_url)
        qr.make(fit=True)
        img = qr.make_image(fill_color=fg_color, back_color=bg_color)

        buffer = BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)

        response = HttpResponse(buffer.getvalue(), content_type="image/png")
        response["Content-Disposition"] = f'attachment; filename="{biz.slug}-qr-code.png"'
        return response

    context = {
        "review_url": review_url,
        "review_link": review_link,
        "business": biz,
        "upgrade_required": getattr(request, "upgrade_required", False),
    }
    return render(request, "dashboard/qr_code.html", context)


@business_required
@role_required("ADMIN", "MANAGER")
@plan_required(Plan.Tier.PRO)
def dashboard_export(request):
    """Export dashboard page with CSV and PDF download options."""
    biz = _get_user_business(request.user)
    if not biz:
        return redirect("dashboard_overview")

    reviews = Review.objects.filter(business=biz)
    total = reviews.count()
    avg_rating = reviews.aggregate(avg=Avg("rating"))["avg"] or 0
    date_range_start = reviews.order_by("created_at").values_list("created_at", flat=True).first()
    date_range_end = reviews.order_by("-created_at").values_list("created_at", flat=True).first()

    context = {
        "business": biz,
        "total_reviews": total,
        "avg_rating": round(avg_rating, 1),
        "date_range_start": date_range_start,
        "date_range_end": date_range_end,
        "upgrade_required": getattr(request, "upgrade_required", False),
    }
    return render(request, "dashboard/export.html", context)


@business_required
@role_required("ADMIN", "MANAGER")
@plan_required(Plan.Tier.PRO)
def dashboard_export_csv(request):
    """Export business reviews as CSV."""
    import csv

    biz = _get_user_business(request.user)
    if not biz:
        return redirect("dashboard_overview")

    reviews = Review.objects.filter(business=biz).order_by("-created_at")

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="{biz.slug}-reviews.csv"'

    writer = csv.writer(response)
    writer.writerow(["Date", "Author", "Rating", "Title", "Content", "Verified"])
    for review in reviews:
        writer.writerow([
            review.created_at.strftime("%Y-%m-%d"),
            review.author_name,
            review.rating,
            review.title,
            review.content,
            "Yes" if review.is_verified else "No",
        ])

    return response


@business_required
@role_required("ADMIN", "MANAGER")
@plan_required(Plan.Tier.PRO)
def dashboard_export_pdf(request):
    """Export business reviews as PDF."""
    from io import BytesIO
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    biz = _get_user_business(request.user)
    if not biz:
        return redirect("dashboard_overview")

    reviews = Review.objects.filter(business=biz).order_by("-created_at")

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5 * inch, bottomMargin=0.5 * inch)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle("Title", parent=styles["Title"], fontSize=18, spaceAfter=12)
    elements.append(Paragraph(f"Reviews for {biz.name}", title_style))
    elements.append(Spacer(1, 12))

    # Summary
    avg = reviews.aggregate(avg=Avg("rating"))["avg"] or 0
    summary = f"Total Reviews: {reviews.count()} | Average Rating: {round(avg, 1)}/5"
    elements.append(Paragraph(summary, styles["Normal"]))
    elements.append(Spacer(1, 20))

    # Table
    data = [["Date", "Author", "Rating", "Title"]]
    for review in reviews[:100]:
        data.append([
            review.created_at.strftime("%Y-%m-%d"),
            review.author_name[:30],
            f"{review.rating}/5",
            review.title[:50] or "No title",
        ])

    if len(data) > 1:
        table = Table(data, colWidths=[1.2 * inch, 1.5 * inch, 0.7 * inch, 3 * inch])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, 0), 10),
            ("FONTSIZE", (0, 1), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        elements.append(table)
    else:
        elements.append(Paragraph("No reviews yet.", styles["Normal"]))

    doc.build(elements)
    buffer.seek(0)

    response = HttpResponse(buffer.getvalue(), content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{biz.slug}-reviews.pdf"'
    return response

