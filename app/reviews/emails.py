from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags


def _site_url():
    return settings.SITE_URL.rstrip("/")


def notify_new_review(review):
    """Notify business owner when a new review is posted."""
    business = review.business
    if not business.claimed_by or not business.notify_new_review:
        return
    owner = business.claimed_by
    if not owner.email:
        return
    subject = f"New {review.rating}★ review on {business.name}"
    html = render_to_string("reviews/emails/new_review.html", {
        "review": review,
        "business": business,
        "site_url": _site_url(),
    })
    send_mail(subject, strip_tags(html), settings.DEFAULT_FROM_EMAIL, [owner.email], html_message=html, fail_silently=True)


def notify_reply_received(review_reply):
    """Notify review author when business replies."""
    review = review_reply.review
    if not review.author or not review.author.email:
        return
    subject = f"{review.business.name} replied to your review"
    html = render_to_string("reviews/emails/reply_received.html", {
        "reply": review_reply,
        "review": review,
        "business": review.business,
        "site_url": _site_url(),
    })
    send_mail(subject, strip_tags(html), settings.DEFAULT_FROM_EMAIL, [review.author.email], html_message=html, fail_silently=True)


def notify_invitation_sent(invitation):
    """Send review invitation email to customer."""
    business = invitation.business
    subject = f"You're invited to review {business.name}"
    html = render_to_string("reviews/emails/invitation.html", {
        "invitation": invitation,
        "business": business,
        "site_url": _site_url(),
    })
    send_mail(subject, strip_tags(html), settings.DEFAULT_FROM_EMAIL, [invitation.customer_email], html_message=html, fail_silently=True)


def notify_invitation_reminder(invitation):
    """Send reminder for pending invitation."""
    business = invitation.business
    subject = f"Reminder: Share your experience with {business.name}"
    html = render_to_string("reviews/emails/invitation_reminder.html", {
        "invitation": invitation,
        "business": business,
        "site_url": _site_url(),
    })
    send_mail(subject, strip_tags(html), settings.DEFAULT_FROM_EMAIL, [invitation.customer_email], html_message=html, fail_silently=True)
