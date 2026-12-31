import logging
from django.conf import settings
from django.core.mail import get_connection, send_mail
from .models import SentNotification

logger = logging.getLogger(__name__)


# Shown at the top of every incident email while the system is being tested.
# To remove it for go-live, change the line below to:  TEST_NOTICE = ''
TEST_NOTICE = 'This email is being sent for testing purposes, so please ignore this email.'


def _incident_email_body(incident):
    notice = f"*** {TEST_NOTICE} ***\n\n" if TEST_NOTICE else ''
    return (
        f"{notice}"
        f"A new incident has been raised on NDCDRS.\n\n"
        f"Ticket:    {incident.ticket_id}\n"
        f"Category:  {incident.source.label if incident.source else 'Uncategorised'}\n"
        f"Priority:  {incident.priority}\n"
        f"Reported by: {incident.reporter.get_full_name() if incident.reporter else 'Unknown'}\n\n"
        f"Details:\n{incident.details}\n\n"
        f"— NDCDRS automated alert"
    )


class _TeamContact:
    """Adapts a RaciTeamMember so it can be handled like a RaciContact."""
    role = 'T'

    def __init__(self, member):
        self.name, self.phone, self.email = member.name, member.phone, member.email


def notify_incident_created(incident):
    demo = settings.DEMO_MODE
    # DEMO_EMAIL_OVERRIDE may hold one address or several separated by commas.
    override_list = [a.strip() for a in
                     getattr(settings, 'DEMO_EMAIL_OVERRIDE', '').split(',') if a.strip()]
    override_email = ', '.join(override_list)

    if not incident.source:
        SentNotification.objects.create(
            incident=incident, channel=SentNotification.Channel.EMAIL,
            recipient_name='(no RACI source on ticket)', status=SentNotification.Status.SKIPPED,
            demo_mode=demo,
        )
        return

    contacts = list(incident.source.raci_contacts.filter(role__in=['R', 'A']))
    # The team members listed under this category are notified too (as role 'T').
    # Anyone who appears twice (e.g. the Accountable person is also on the team)
    # is emailed only once.
    seen = {(c.email or c.phone or c.name).lower() for c in contacts}
    for m in incident.source.team_members.all():
        key = (m.email or m.phone or m.name).lower()
        if key in seen:
            continue
        seen.add(key)
        contacts.append(_TeamContact(m))
    if not contacts:
        SentNotification.objects.create(
            incident=incident, channel=SentNotification.Channel.EMAIL,
            recipient_name='(no RACI contacts configured for source)',
            status=SentNotification.Status.SKIPPED, demo_mode=demo,
        )
        return

    subject = f'{"[TEST] " if TEST_NOTICE else ""}[NDCDRS] New incident {incident.ticket_id} — {incident.priority} priority'
    body = _incident_email_body(incident)

    # DEMO_EMAIL_OVERRIDE wins over everything else: it's a temporary setting for
    # showing a manager/stakeholder that the email pipeline genuinely works,
    # before every RACI/officer contact has a real email on file. It sends ONE
    # real email to the override address(es) that lists everyone who would
    # normally have received it.
    if override_email:
        who = '\n'.join(
            f'  - {c.name} ({c.role}) at {c.email or "no email on file"}' for c in contacts)
        status, error = SentNotification.Status.SENT, ''
        try:
            send_mail(
                subject,
                body + f'\n\n[DEMO: in real use this would go to:\n{who}]',
                settings.DEFAULT_FROM_EMAIL, override_list, fail_silently=False,
            )
        except Exception as exc:
            logger.exception('Failed to send demo-override incident notification email')
            status, error = SentNotification.Status.FAILED, str(exc)
        for contact in contacts:
            SentNotification.objects.create(
                incident=incident, channel=SentNotification.Channel.EMAIL,
                raci_role=contact.role, recipient_name=f'{contact.name} (demo override)',
                recipient_address=override_email, status=status,
                demo_mode=False, error=error,
            )
        return

    # One SMTP connection is reused for every email (opening a new one per
    # person is what made raising an incident slow).
    connection = get_connection()
    try:
        connection.open()
    except Exception:
        logger.exception('Could not open the mail connection up front')

    for contact in contacts:
        if not contact.email:
            SentNotification.objects.create(
                incident=incident, channel=SentNotification.Channel.EMAIL,
                raci_role=contact.role, recipient_name=contact.name,
                recipient_address=contact.phone,
                status=SentNotification.Status.SKIPPED, demo_mode=demo,
                error='No email on file for this contact — add one via /admin/.',
            )
            continue

        if demo:
            logger.info('[DEMO_MODE] Would email %s <%s>: %s', contact.name, contact.email, subject)
            SentNotification.objects.create(
                incident=incident, channel=SentNotification.Channel.EMAIL,
                raci_role=contact.role, recipient_name=contact.name,
                recipient_address=contact.email,
                status=SentNotification.Status.DEMO, demo_mode=True,
            )
            continue

        try:
            send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [contact.email],
                      fail_silently=False, connection=connection)
            SentNotification.objects.create(
                incident=incident, channel=SentNotification.Channel.EMAIL,
                raci_role=contact.role, recipient_name=contact.name,
                recipient_address=contact.email,
                status=SentNotification.Status.SENT, demo_mode=False,
            )
        except Exception as exc:
            logger.exception('Failed to send incident notification email')
            SentNotification.objects.create(
                incident=incident, channel=SentNotification.Channel.EMAIL,
                raci_role=contact.role, recipient_name=contact.name,
                recipient_address=contact.email,
                status=SentNotification.Status.FAILED, demo_mode=False, error=str(exc),
            )

    try:
        connection.close()
    except Exception:
        pass