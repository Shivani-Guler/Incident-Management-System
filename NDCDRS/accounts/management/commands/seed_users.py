from django.core.management.base import BaseCommand
from accounts.models import User

DEMO_USERS = [
    ('Rahul Verma', 'director@ndcdrs.gov.in', 'director123', User.Role.DIRECTOR),
    ('Neha Gupta', 'admin@ndcdrs.gov.in', 'admin123', User.Role.ADMIN),
    ('Priya Sharma', 'shift.incharge@ndcdrs.gov.in', 'shift123', User.Role.SHIFT_INCHARGE),
    ('Alex Kumar', 'user@ndcdrs.gov.in', 'user123', User.Role.USER),
]

class Command(BaseCommand):
    help = 'Seeds demo users.'

    def handle(self, *args, **options):
        created = 0
        for full_name, email, password, role in DEMO_USERS:
            if User.objects.filter(email=email).exists():
                continue
            first, _, last = full_name.partition(' ')
            user = User(username=email, email=email, first_name=first, last_name=last, role=role)
            user.set_password(password)
            user.save()
            created += 1
        self.stdout.write(self.style.SUCCESS(f'Seeded {created} demo users.'))
