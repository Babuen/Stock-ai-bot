import logging
from django.core.cache import cache
from django.core.management.base import BaseCommand
from django.db import transaction
from stocks.models import Stock

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Re-activate all companies in the database (sets is_active=True for all records)."

    def handle(self, *args, **options):
        self.stdout.write("Re-activating all companies in the database...")

        with transaction.atomic():
            activated_count = Stock.objects.update(is_active=True)
            deactivated_count = Stock.objects.filter(is_active=False).count()

        cache.clear()

        total_count = Stock.objects.count()
        self.stdout.write(
            self.style.SUCCESS(
                f"\nSuccessfully re-activated all companies inside atomic transaction:\n"
                f"  • Total companies in database: {total_count}\n"
                f"  • Activated companies:         {activated_count}\n"
                f"  • Deactivated companies:       {deactivated_count}\n"
                f"  • Cache cleared:               Yes"
            )
        )
