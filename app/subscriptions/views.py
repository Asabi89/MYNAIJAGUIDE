"""Subscription checkout and payment callback views."""

import uuid

from django.conf import settings
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from app.business.decorators import business_required
from .models import Plan, Subscription
from .paystack import initialize_transaction, verify_transaction


@business_required
def initiate_payment(request):
    """Start Paystack payment for a plan upgrade."""
    if request.method != "POST":
        return redirect("dashboard_manage_plan")

    plan_id = request.POST.get("plan_id")
    billing = request.POST.get("billing", "monthly")
    plan = get_object_or_404(Plan, pk=plan_id, is_active=True)

    if plan.tier == Plan.Tier.FREE:
        # Downgrade to free — no payment needed
        subscription = getattr(request.user, "subscription", None)
        if subscription:
            subscription.plan = plan
            subscription.is_yearly = False
            subscription.status = Subscription.Status.ACTIVE
            subscription.current_period_end = None
            subscription.cancelled_at = timezone.now()
            subscription.save()
        messages.success(request, "Downgraded to Free plan.")
        return redirect("dashboard_manage_plan")

    is_yearly = billing == "yearly"
    amount = plan.price_yearly if is_yearly else plan.price_monthly
    amount_kobo = int(amount * 100)

    reference = f"mng-{uuid.uuid4().hex[:16]}"
    callback_url = request.build_absolute_uri("/for-business/dashboard/payment/verify/")

    result = initialize_transaction(
        email=request.user.email,
        amount_kobo=amount_kobo,
        reference=reference,
        callback_url=callback_url,
        metadata={
            "plan_id": plan.id,
            "plan_tier": plan.tier,
            "user_id": request.user.id,
            "billing": billing,
        },
    )

    if result and result.get("authorization_url"):
        # Store reference in session for verification
        request.session["paystack_reference"] = reference
        request.session["paystack_plan_id"] = plan.id
        request.session["paystack_billing"] = billing
        return redirect(result["authorization_url"])

    messages.error(request, "Could not initialize payment. Please try again.")
    return redirect("dashboard_manage_plan")


@business_required
def verify_payment(request):
    """Verify Paystack payment callback."""
    reference = request.GET.get("reference") or request.session.get("paystack_reference")
    if not reference:
        messages.error(request, "Invalid payment reference.")
        return redirect("dashboard_manage_plan")

    result = verify_transaction(reference)

    if result:
        plan_id = request.session.pop("paystack_plan_id", None)
        billing = request.session.pop("paystack_billing", "monthly")
        request.session.pop("paystack_reference", None)

        if plan_id:
            plan = Plan.objects.filter(pk=plan_id, is_active=True).first()
            if plan:
                is_yearly = billing == "yearly"
                period_days = 365 if is_yearly else 30
                period_end = timezone.now() + timezone.timedelta(days=period_days)

                subscription, created = Subscription.objects.get_or_create(
                    user=request.user,
                    defaults={
                        "plan": plan,
                        "is_yearly": is_yearly,
                        "status": Subscription.Status.ACTIVE,
                        "current_period_end": period_end,
                    },
                )
                if not created:
                    subscription.plan = plan
                    subscription.is_yearly = is_yearly
                    subscription.status = Subscription.Status.ACTIVE
                    subscription.current_period_end = period_end
                    subscription.cancelled_at = None
                    subscription.save()

                messages.success(request, f"Payment successful! Upgraded to {plan.name}.")
                return redirect("dashboard_manage_plan")

    messages.error(request, "Payment verification failed. Please contact support.")
    return redirect("dashboard_manage_plan")


@csrf_exempt
@require_POST
def paystack_webhook(request):
    """Handle Paystack webhook events."""
    # Placeholder — in production, verify signature and process events
    return HttpResponse(status=200)

