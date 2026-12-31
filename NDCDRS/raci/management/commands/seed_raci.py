from django.core.management.base import BaseCommand
from django.db import transaction

from raci.models import RaciContact, RaciScenario, RaciSource, RaciTeamMember
from raci.seed_data import SOURCE_DATA
from raci.contact_emails import CONTACT_EMAILS
import re


def _key(phone):
    return re.sub(r'\D', '', phone or '')[-10:]


class Command(BaseCommand):
    help = 'Seeds the RACI matrix into the database.'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true')

    @transaction.atomic
    def handle(self, *args, **options):
        # Remember emails already entered (e.g. via /admin/) so re-seeding never wipes them.
        kept = {}
        for model in (RaciContact, RaciTeamMember):
            for obj in model.objects.exclude(email=''):
                kept.setdefault(_key(obj.phone), obj.email)
        if options['reset']:
            RaciSource.objects.all().delete()

        def email_for(phone):
            return CONTACT_EMAILS.get(_key(phone)) or kept.get(_key(phone), '')

        created, updated = 0, 0
        for order, (key, data) in enumerate(SOURCE_DATA.items()):
            source, was_created = RaciSource.objects.update_or_create(
                key=key, defaults={'label': data['label'], 'order': order},
            )
            created += int(was_created)
            updated += int(not was_created)

            source.scenarios.all().delete()
            for s_order, text in enumerate(data['scenarios']):
                RaciScenario.objects.create(source=source, text=text, order=s_order)

            source.raci_contacts.all().delete()
            source.team_members.all().delete()
            raci = data.get('raci')
            if raci:
                for role in ('R', 'A', 'C', 'I'):
                    name, phone = raci[role]
                    RaciContact.objects.create(source=source, role=role, name=name, phone=phone, email=email_for(phone))
                for t_order, (name, phone) in enumerate(raci.get('team', [])):
                    RaciTeamMember.objects.create(source=source, name=name, phone=phone, email=email_for(phone), order=t_order)

        self.stdout.write(self.style.SUCCESS(f'RACI seed complete: {created} created, {updated} updated.'))
