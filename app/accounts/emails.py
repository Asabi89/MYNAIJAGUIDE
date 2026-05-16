from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags


def _site_url():
    return settings.SITE_URL.rstrip("/")


def send_team_invite_email(member, temp_password, accept_url):
    """Send team invitation email with login credentials."""
    subject = f"You're invited to join {member.business.name}'s team on MyNaijaGuide"
    html = render_to_string("accounts/emails/team_invite.html", {
        "member_name": member.name,
        "business_name": member.business.name,
        "role_display": member.get_role_display(),
        "email": member.email,
        "temp_password": temp_password,
        "accept_url": accept_url,
        "site_url": _site_url(),
    })
    send_mail(
        subject=subject,
        message=strip_tags(html),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[member.email],
        html_message=html,
        fail_silently=True,
    )


def send_otp_email(email, otp_code):
    subject = f"Your verification code: {otp_code}"
    html_message = render_to_string("accounts/emails/otp_email.html", {
        "otp_code": otp_code,
    })
    plain_message = strip_tags(html_message)
    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        html_message=html_message,
        fail_silently=False,
    )
