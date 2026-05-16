"""Review submission, moderation-related forms, and link/invitation entry points."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Avg, F, Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from app.business.models import Business
from app.reviews.emails import notify_new_review
from .models import Review, ReviewInvitation, ReviewLink, ReviewReply, ReviewReport, ReviewVote

MAX_REVIEW_PHOTOS = 5
MAX_REVIEW_PHOTO_SIZE = 5 * 1024 * 1024


def _handle_auto_reply(review):
    """Create an auto-reply if the business has auto-reply enabled."""
    biz = review.business
    if not biz.auto_reply_enabled or not biz.auto_reply_message or not biz.claimed_by:
        return
    if hasattr(review, "reply"):
        return
    ReviewReply.objects.create(
        review=review,
        user=biz.claimed_by,
        content=biz.auto_reply_message,
    )


def business_search_api(request):
    q = request.GET.get('q', '').strip()
    if len(q) < 2:
        return JsonResponse({'results': []})

    businesses = Business.objects.filter(
        Q(name__icontains=q) | Q(city__icontains=q)
    ).select_related('category')[:8]

    results = []
    for biz in businesses:
        results.append({
            'id': biz.id,
            'name': biz.name,
            'slug': biz.slug,
            'logo': biz.logo.url if biz.logo else None,
            'category': biz.category.name if biz.category else '',
            'city': biz.city,
            'state': biz.state,
            'avg_rating': str(biz.avg_rating),
            'review_count': biz.review_count,
        })

    return JsonResponse({'results': results})


@login_required
def write_review(request):
    if request.method == "POST":
        business_id = request.POST.get("business_id")
        rating = request.POST.get("rating")
        title = request.POST.get("title", "")
        content = request.POST.get("body", "")
        photos = request.FILES.getlist("photos")

        errors = []

        # Validate rating
        try:
            rating = int(rating)
            if rating < 1 or rating > 5:
                errors.append("Rating must be between 1 and 5.")
        except (TypeError, ValueError):
            errors.append("Rating must be between 1 and 5.")

        # Validate business
        business = None
        try:
            business = Business.objects.get(pk=business_id)
        except (Business.DoesNotExist, ValueError, TypeError):
            errors.append("Please select a valid business.")

        # Validate content
        if not content.strip():
            errors.append("Review content is required.")

        if len(photos) > MAX_REVIEW_PHOTOS:
            errors.append(f"You can upload up to {MAX_REVIEW_PHOTOS} photos.")

        for photo in photos:
            content_type = getattr(photo, "content_type", "")
            if content_type and not content_type.startswith("image/"):
                errors.append("Uploaded files must be images.")
                break
            if photo.size > MAX_REVIEW_PHOTO_SIZE:
                errors.append("Each photo must be 5MB or smaller.")
                break

        # Check for duplicate
        if business and not errors:
            if Review.objects.filter(business_id=business_id, author=request.user).exists():
                errors.append("You have already reviewed this business.")

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, "reviews/write-review.html", {
                "selected_business": business,
                "submitted_rating": request.POST.get("rating"),
                "submitted_title": title,
                "submitted_content": content,
            })

        from app.pages.models import SiteSettings
        site = SiteSettings.load()

        # Check if user has approved identity verification
        has_identity_verified = hasattr(request.user, 'identity_verification') and request.user.identity_verification.status == "APPROVED"

        review = Review.objects.create(
            business=business,
            author=request.user,
            author_name=request.user.get_full_name() or request.user.email,
            author_email=request.user.email,
            rating=rating,
            title=title,
            content=content,
            is_verified=has_identity_verified,
            is_approved=not site.review_moderation_enabled,
        )

        # Save uploaded photos (up to 5)
        from .models import ReviewImage

        for photo in photos[:MAX_REVIEW_PHOTOS]:
            ReviewImage.objects.create(review=review, image=photo)

        notify_new_review(review)
        _handle_auto_reply(review)
        messages.success(request, "Your review has been submitted successfully!")
        return redirect("business_detail", slug=business.slug)

    # GET
    context = {}
    business_slug = request.GET.get("business")
    if business_slug:
        try:
            context["selected_business"] = Business.objects.get(slug=business_slug)
        except Business.DoesNotExist:
            pass
    return render(request, "reviews/write-review.html", context)


@login_required
def my_reviews(request):
    reviews_qs = Review.objects.filter(author=request.user).select_related("business", "reply")

    stats = {
        "total": reviews_qs.count(),
        "avg_rating": reviews_qs.aggregate(avg=Avg("rating"))["avg"] or 0,
        # Sum the helpful votes across the user's reviews so the dashboard card reflects
        # real engagement instead of a hard-coded placeholder.
        "helpful_votes": ReviewVote.objects.filter(
            review__author=request.user,
            is_helpful=True,
        ).count(),
    }

    paginator = Paginator(reviews_qs, 10)
    page_number = request.GET.get("page")
    reviews = paginator.get_page(page_number)

    return render(request, "reviews/my-reviews.html", {
        "reviews": reviews,
        "stats": stats,
    })


@login_required
def edit_review(request, pk):
    review = get_object_or_404(Review, pk=pk, author=request.user)

    if request.method == "POST":
        rating = request.POST.get("rating")
        title = request.POST.get("title", "")
        content = request.POST.get("body", "")

        errors = []

        try:
            rating = int(rating)
            if rating < 1 or rating > 5:
                errors.append("Rating must be between 1 and 5.")
        except (TypeError, ValueError):
            errors.append("Rating must be between 1 and 5.")

        if not content.strip():
            errors.append("Review content is required.")

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, "reviews/edit-review.html", {"review": review})

        review.rating = rating
        review.title = title
        review.content = content
        review.save()
        messages.success(request, "Your review has been updated.")
        return redirect("my_reviews")

    return render(request, "reviews/edit-review.html", {"review": review})


@login_required
def delete_review(request, pk):
    if request.method != "POST":
        return redirect("my_reviews")

    review = get_object_or_404(Review, pk=pk, author=request.user)
    review.delete()
    messages.success(request, "Your review has been deleted.")
    return redirect("my_reviews")


@login_required
def toggle_helpful(request, pk):
    if request.method != "POST":
        return redirect("home")
    review = get_object_or_404(Review, pk=pk)
    vote, created = ReviewVote.objects.get_or_create(user=request.user, review=review)
    if not created:
        vote.delete()
        is_helpful = False
    else:
        is_helpful = True

    new_count = review.votes.count()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'is_helpful': is_helpful, 'count': new_count})

    if is_helpful:
        messages.success(request, "Thanks for your feedback!")
    else:
        messages.info(request, "Vote removed.")
    return redirect(request.META.get("HTTP_REFERER", "/"))


@login_required
def report_review(request, pk):
    review = get_object_or_404(Review, pk=pk)
    if request.method == "POST":
        reason = request.POST.get("reason", "OTHER")
        details = request.POST.get("details", "")
        if ReviewReport.objects.filter(user=request.user, review=review).exists():
            messages.warning(request, "You have already reported this review.")
        else:
            ReviewReport.objects.create(user=request.user, review=review, reason=reason, details=details)
            messages.success(request, "Report submitted. We'll review it shortly.")
        return redirect("business_detail", slug=review.business.slug)
    reasons = ReviewReport.Reason.choices
    return render(request, "reviews/report.html", {"review": review, "reasons": reasons})


def _submit_invitation_review(request, invitation, rating, title, content, author_name):
    """Validate and create a review from an invitation. Returns (review, errors)."""
    errors = []

    try:
        rating = int(rating)
        if rating < 1 or rating > 5:
            errors.append("Rating must be between 1 and 5.")
    except (TypeError, ValueError):
        errors.append("Rating must be between 1 and 5.")

    if not content.strip():
        errors.append("Review content is required.")

    if errors:
        return None, errors

    from app.pages.models import SiteSettings
    site = SiteSettings.load()

    has_identity_verified = (
        request.user.is_authenticated
        and hasattr(request.user, 'identity_verification')
        and request.user.identity_verification.status == "APPROVED"
    )

    review = Review.objects.create(
        business=invitation.business,
        author=request.user if request.user.is_authenticated else None,
        author_name=author_name,
        author_email=invitation.customer_email,
        rating=rating,
        title=title,
        content=content,
        is_verified=has_identity_verified,
        is_approved=not site.review_moderation_enabled,
    )

    _handle_auto_reply(review)
    invitation.status = ReviewInvitation.Status.COMPLETED
    invitation.completed_at = timezone.now()
    invitation.save()

    return review, []


def invitation_review(request, token):
    invitation = get_object_or_404(ReviewInvitation, token=token)

    if invitation.status == ReviewInvitation.Status.COMPLETED:
        return render(request, "reviews/invitation-review.html", {
            "invitation": invitation,
            "completed": True,
        })

    if invitation.status != ReviewInvitation.Status.OPENED:
        invitation.status = ReviewInvitation.Status.OPENED
        invitation.opened_at = timezone.now()
        invitation.save()

    # After login/signup, auto-submit the review saved in session
    pending = request.session.get("pending_invitation_review")
    if request.method == "GET" and request.user.is_authenticated and pending and pending.get("token") == token:
        del request.session["pending_invitation_review"]
        review, errors = _submit_invitation_review(
            request, invitation,
            rating=pending["rating"],
            title=pending.get("title", ""),
            content=pending["content"],
            author_name=pending.get("name", "") or request.user.get_full_name() or invitation.customer_name,
        )
        if review:
            messages.success(request, "Your review has been submitted successfully!")
            return redirect("business_detail", slug=invitation.business.slug)
        for error in errors:
            messages.error(request, error)

    if request.method == "POST":
        rating = request.POST.get("rating")
        title = request.POST.get("title", "")
        content = request.POST.get("body", "")
        author_name = request.POST.get("name", "").strip() or invitation.customer_name

        # If not authenticated, save to session and redirect to signup/login
        if not request.user.is_authenticated:
            # Validate first so user sees errors before being asked to sign up
            errors = []
            try:
                r = int(rating)
                if r < 1 or r > 5:
                    errors.append("Rating must be between 1 and 5.")
            except (TypeError, ValueError):
                errors.append("Rating must be between 1 and 5.")
            if not content.strip():
                errors.append("Review content is required.")

            if errors:
                for error in errors:
                    messages.error(request, error)
                return render(request, "reviews/invitation-review.html", {
                    "invitation": invitation,
                    "submitted_name": request.POST.get("name", ""),
                    "submitted_rating": request.POST.get("rating"),
                    "submitted_title": title,
                    "submitted_content": content,
                })

            request.session["pending_invitation_review"] = {
                "token": token,
                "rating": rating,
                "title": title,
                "content": content,
                "name": author_name,
            }
            return render(request, "reviews/invitation-review.html", {
                "invitation": invitation,
                "show_auth_prompt": True,
                "submitted_name": request.POST.get("name", ""),
                "submitted_rating": request.POST.get("rating"),
                "submitted_title": title,
                "submitted_content": content,
            })

        review, errors = _submit_invitation_review(
            request, invitation,
            rating=rating, title=title, content=content, author_name=author_name,
        )
        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, "reviews/invitation-review.html", {
                "invitation": invitation,
                "submitted_name": request.POST.get("name", ""),
                "submitted_rating": request.POST.get("rating"),
                "submitted_title": title,
                "submitted_content": content,
            })

        messages.success(request, "Your review has been submitted successfully!")
        return redirect("business_detail", slug=invitation.business.slug)

    return render(request, "reviews/invitation-review.html", {
        "invitation": invitation,
    })


def review_link_page(request, review_link):
    business = review_link.business

    ReviewLink.objects.filter(pk=review_link.pk).update(visits=F("visits") + 1)

    # After login/signup, auto-submit the review saved in session
    pending = request.session.get("pending_review_link")
    if request.method == "GET" and request.user.is_authenticated and pending and pending.get("slug") == review_link.slug:
        del request.session["pending_review_link"]
        # Reconstruct a fake POST-like state for validation
        review, errors = _submit_review_link_from_session(
            request, review_link,
            rating=pending["rating"],
            title=pending.get("title", ""),
            content=pending["content"],
        )
        if review:
            messages.success(request, "Your review has been submitted successfully!")
            return redirect("business_detail", slug=business.slug)
        for error in errors:
            messages.error(request, error)

    if request.method == "POST":
        rating = request.POST.get("rating")
        title = request.POST.get("title", "")
        content = request.POST.get("body", "")

        # If not authenticated, validate then save to session
        if not request.user.is_authenticated:
            errors = []
            try:
                r = int(rating)
                if r < 1 or r > 5:
                    errors.append("Rating must be between 1 and 5.")
            except (TypeError, ValueError):
                errors.append("Rating must be between 1 and 5.")
            if not content.strip():
                errors.append("Review content is required.")

            if errors:
                for error in errors:
                    messages.error(request, error)
                return render(request, "reviews/review-link.html", {
                    "review_link": review_link,
                    "business": business,
                    "submitted_rating": request.POST.get("rating"),
                    "submitted_title": title,
                    "submitted_content": content,
                })

            request.session["pending_review_link"] = {
                "slug": review_link.slug,
                "rating": rating,
                "title": title,
                "content": content,
            }
            return render(request, "reviews/review-link.html", {
                "review_link": review_link,
                "business": business,
                "show_auth_prompt": True,
                "submitted_rating": request.POST.get("rating"),
                "submitted_title": title,
                "submitted_content": content,
            })

        # Authenticated POST
        errors = []

        try:
            rating_int = int(rating)
            if rating_int < 1 or rating_int > 5:
                errors.append("Rating must be between 1 and 5.")
        except (TypeError, ValueError):
            errors.append("Rating must be between 1 and 5.")

        if not content.strip():
            errors.append("Review content is required.")

        if not errors and Review.objects.filter(business=business, author=request.user).exists():
            errors.append("You have already reviewed this business.")

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, "reviews/review-link.html", {
                "review_link": review_link,
                "business": business,
                "submitted_rating": request.POST.get("rating"),
                "submitted_title": title,
                "submitted_content": content,
            })

        from app.pages.models import SiteSettings
        site = SiteSettings.load()

        has_identity_verified = hasattr(request.user, 'identity_verification') and request.user.identity_verification.status == "APPROVED"

        review = Review.objects.create(
            business=business,
            author=request.user,
            author_name=request.user.get_full_name() or request.user.email,
            author_email=request.user.email,
            rating=int(rating),
            title=title,
            content=content,
            is_verified=has_identity_verified,
            is_approved=not site.review_moderation_enabled,
        )

        _handle_auto_reply(review)
        ReviewLink.objects.filter(pk=review_link.pk).update(
            reviews_from_link=F("reviews_from_link") + 1,
        )

        messages.success(request, "Your review has been submitted successfully!")
        return redirect("business_detail", slug=business.slug)

    return render(request, "reviews/review-link.html", {
        "review_link": review_link,
        "business": business,
    })


def _submit_review_link_from_session(request, review_link, rating, title, content):
    """Create a review from session-saved data after auth. Returns (review, errors)."""
    business = review_link.business
    errors = []

    try:
        rating = int(rating)
        if rating < 1 or rating > 5:
            errors.append("Rating must be between 1 and 5.")
    except (TypeError, ValueError):
        errors.append("Rating must be between 1 and 5.")

    if not content or not content.strip():
        errors.append("Review content is required.")

    if not errors and Review.objects.filter(business=business, author=request.user).exists():
        errors.append("You have already reviewed this business.")

    if errors:
        return None, errors

    from app.pages.models import SiteSettings
    site = SiteSettings.load()

    has_identity_verified = hasattr(request.user, 'identity_verification') and request.user.identity_verification.status == "APPROVED"

    review = Review.objects.create(
        business=business,
        author=request.user,
        author_name=request.user.get_full_name() or request.user.email,
        author_email=request.user.email,
        rating=rating,
        title=title,
        content=content,
        is_verified=has_identity_verified,
        is_approved=not site.review_moderation_enabled,
    )

    _handle_auto_reply(review)
    ReviewLink.objects.filter(pk=review_link.pk).update(
        reviews_from_link=F("reviews_from_link") + 1,
    )

    return review, []


def review_page_dispatcher(request, identifier):
    try:
        invitation = ReviewInvitation.objects.get(token=identifier)
        return invitation_review(request, invitation.token)
    except ReviewInvitation.DoesNotExist:
        pass

    try:
        review_link = ReviewLink.objects.select_related("business__category").get(slug=identifier)
        return review_link_page(request, review_link)
    except ReviewLink.DoesNotExist:
        raise Http404

