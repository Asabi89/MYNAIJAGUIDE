from django.core.management.base import BaseCommand
from django.utils import timezone
from app.reviews.models import ReviewInvitation
from app.reviews.emails import notify_invitation_reminder


class Command(BaseCommand):
    help = "Send notification emails (reminders, digests)"

    def add_arguments(self, parser):
        parser.add_argument("--reminders", action="store_true", help="Send invitation reminders")

    def handle(self, *args, **options):
        if options["reminders"]:
            self.send_reminders()

    def send_reminders(self):
        three_days_ago = timezone.now() - timezone.timedelta(days=3)
        pending = ReviewInvitation.objects.filter(
            status=ReviewInvitation.Status.SENT,
            sent_at__lte=three_days_ago,
        )
        count = 0
        for invitation in pending:
            notify_invitation_reminder(invitation)
            count += 1
        self.stdout.write(self.style.SUCCESS(f"Sent {count} reminder(s)."))

