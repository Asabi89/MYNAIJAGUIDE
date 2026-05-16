from django.db import migrations


def set_plan_values(apps, schema_editor):
    Plan = apps.get_model("subscriptions", "Plan")

    Plan.objects.update_or_create(
        tier="FREE",
        defaults={
            "name": "Free",
            "price_monthly": 0,
            "price_yearly": 0,
            "review_replies_per_month": 80,
            "email_invites_per_month": 50,
            "sms_invites_per_month": 0,
            "team_members": 1,
            "has_analytics": False,
            "has_review_widgets": False,
            "has_competitor_benchmarking": False,
            "has_sentiment_analysis": False,
            "has_api_access": False,
            "has_qr_code": False,
            "has_review_templates": False,
            "has_verified_badge": False,
            "has_export": False,
            "sort_order": 0,
            "is_active": True,
        },
    )

    Plan.objects.update_or_create(
        tier="PRO",
        defaults={
            "name": "Pro",
            "price_monthly": 30,
            "price_yearly": 300,
            "review_replies_per_month": 200,
            "email_invites_per_month": 150,
            "sms_invites_per_month": 0,
            "team_members": 5,
            "has_analytics": True,
            "has_review_widgets": True,
            "has_competitor_benchmarking": False,
            "has_sentiment_analysis": True,
            "has_api_access": False,
            "has_qr_code": True,
            "has_review_templates": True,
            "has_verified_badge": True,
            "has_export": True,
            "sort_order": 1,
            "is_active": True,
        },
    )

    Plan.objects.update_or_create(
        tier="ENTERPRISE",
        defaults={
            "name": "Enterprise",
            "price_monthly": 99,
            "price_yearly": 990,
            "review_replies_per_month": -1,
            "email_invites_per_month": -1,
            "sms_invites_per_month": -1,
            "team_members": 999,
            "has_analytics": True,
            "has_review_widgets": True,
            "has_competitor_benchmarking": True,
            "has_sentiment_analysis": True,
            "has_api_access": True,
            "has_qr_code": True,
            "has_review_templates": True,
            "has_verified_badge": True,
            "has_export": True,
            "sort_order": 2,
            "is_active": True,
        },
    )


class Migration(migrations.Migration):
    dependencies = [
        ("subscriptions", "0002_alter_plan_tier"),
    ]

    operations = [
        migrations.RunPython(set_plan_values, migrations.RunPython.noop),
    ]
