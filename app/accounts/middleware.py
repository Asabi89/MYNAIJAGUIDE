from django.shortcuts import redirect
from django.urls import reverse


class ForcePasswordChangeMiddleware:
    """Redirect users with must_change_password=True to the change password page."""

    EXEMPT_URLS = None

    def __init__(self, get_response):
        self.get_response = get_response
        self.EXEMPT_URLS = [
            reverse("force_change_password"),
            reverse("logout"),
        ]

    def __call__(self, request):
        if (
            request.user.is_authenticated
            and getattr(request.user, "must_change_password", False)
            and request.path not in self.EXEMPT_URLS
        ):
            return redirect("force_change_password")
        return self.get_response(request)
