from django.core.management.base import BaseCommand
from django.db import transaction

from raci.models import EscalationContact
from raci.escalation_seed_data import ESCALATION_CONTACTS


class Command(BaseCommand):
    help = 'Seeds vendor/OEM escalation-matrix contacts and NDC-DRS-BLR officer contacts (from escalation_matrix.pdf).'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true')

    @transaction.atomic
    def handle(self, *args, **options):
        if options['reset']:
            EscalationContact.objects.all().delete()

        created, updated = 0, 0
        order_by_category = {}
        for category, level, name, designation, phone, email, notes in ESCALATION_CONTACTS:
            order = order_by_category.get(category, 0)
            order_by_category[category] = order + 1

            obj, was_created = EscalationContact.objects.update_or_create(
                category=category, name=name, level=level,
                defaults={
                    'designation': designation,
                    'phone': phone,
                    'email': email,
                    'notes': notes,
                    'order': order,
                },
            )
            created += int(was_created)
            updated += int(not was_created)

        self.stdout.write(self.style.SUCCESS(
            f'Escalation contacts seed complete: {created} created, {updated} updated.'
        ))
