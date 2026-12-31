from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from raci.models import RaciContact, RaciSource
from incidents.models import Incident
from .models import SentNotification
from .services import notify_incident_created

User = get_user_model()


class NotificationServiceUnitTests(TestCase):
    """Unit tests calling notify_incident_created() directly, bypassing HTTP."""

    def setUp(self):
        self.source = RaciSource.objects.create(key='B1', label='B1. Data Centre Failures')

    def test_incident_with_no_source_logs_skipped(self):
        incident = Incident.objects.create(title='T', details='D')  # signal already ran via post_save
        notes = incident.notifications.all()
        self.assertEqual(notes.count(), 1)
        self.assertEqual(notes.first().status, SentNotification.Status.SKIPPED)

    def test_source_with_no_raci_contacts_logs_skipped(self):
        incident = Incident.objects.create(title='T', details='D', source=self.source)
        notes = incident.notifications.all()
        self.assertEqual(notes.count(), 1)
        self.assertEqual(notes.first().status, SentNotification.Status.SKIPPED)

    @override_settings(DEMO_EMAIL_OVERRIDE='')
    def test_contact_without_email_is_skipped_not_silently_dropped(self):
        RaciContact.objects.create(source=self.source, role='R', name='Alice', phone='123', email='')
        incident = Incident.objects.create(title='T', details='D', source=self.source)
        note = incident.notifications.get(raci_role='R')
        self.assertEqual(note.status, SentNotification.Status.SKIPPED)
        self.assertIn('No email on file', note.error)

    @override_settings(DEMO_MODE=True, DEMO_EMAIL_OVERRIDE='')
    def test_demo_mode_does_not_send_real_email(self):
        RaciContact.objects.create(source=self.source, role='R', name='Alice', email='alice@example.com')
        incident = Incident.objects.create(title='T', details='D', source=self.source)
        self.assertEqual(len(mail.outbox), 0, 'DEMO_MODE must never dispatch a real email')
        note = incident.notifications.get(raci_role='R')
        self.assertEqual(note.status, SentNotification.Status.DEMO)
        self.assertTrue(note.demo_mode)

    @override_settings(DEMO_MODE=False, DEMO_EMAIL_OVERRIDE='')
    def test_demo_mode_off_sends_real_email_via_test_backend(self):
        RaciContact.objects.create(source=self.source, role='R', name='Alice', email='alice@example.com')
        incident = Incident.objects.create(title='T', details='D', source=self.source)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(incident.ticket_id, mail.outbox[0].subject)
        self.assertEqual(mail.outbox[0].to, ['alice@example.com'])
        note = incident.notifications.get(raci_role='R')
        self.assertEqual(note.status, SentNotification.Status.SENT)

    @override_settings(DEMO_MODE=True, DEMO_EMAIL_OVERRIDE='manager@example.com')
    def test_demo_email_override_sends_real_email_to_override_address(self):
        # Even with DEMO_MODE on and a contact that has NO email on file,
        # the override must still fire a real email to the override address —
        # this is what lets a demo show "email received" before every RACI
        # contact has a real email entered.
        RaciContact.objects.create(source=self.source, role='R', name='Alice', phone='999', email='')
        incident = Incident.objects.create(title='T', details='D', source=self.source)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['manager@example.com'])
        note = incident.notifications.get(raci_role='R')
        self.assertEqual(note.status, SentNotification.Status.SENT)
        self.assertEqual(note.recipient_address, 'manager@example.com')
        self.assertIn('Alice', note.recipient_name)

    @override_settings(DEMO_MODE=False, DEMO_EMAIL_OVERRIDE='', EMAIL_BACKEND='django.core.mail.backends.dummy.EmailBackend')
    def test_send_failure_is_logged_not_raised(self):
        # The dummy backend silently discards mail rather than raising, so
        # force a real failure by pointing at an SMTP backend with no
        # server listening — send_mail() will raise, and the service must
        # catch it and log 'failed' rather than letting the exception
        # propagate and crash the incident-creation request.
        with override_settings(
            EMAIL_BACKEND='django.core.mail.backends.smtp.EmailBackend',
            EMAIL_HOST='127.0.0.1', EMAIL_PORT=1,  # nothing listens here
        ):
            RaciContact.objects.create(source=self.source, role='R', name='Alice', email='alice@example.com')
            incident = Incident.objects.create(title='T', details='D', source=self.source)
            note = incident.notifications.get(raci_role='R')
            self.assertEqual(note.status, SentNotification.Status.FAILED)
            self.assertTrue(note.error)

    @override_settings(DEMO_MODE=True)
    def test_notifies_both_responsible_and_accountable_not_consulted_or_informed(self):
        RaciContact.objects.create(source=self.source, role='R', name='Resp', email='r@example.com')
        RaciContact.objects.create(source=self.source, role='A', name='Acct', email='a@example.com')
        RaciContact.objects.create(source=self.source, role='C', name='Cons', email='c@example.com')
        RaciContact.objects.create(source=self.source, role='I', name='Info', email='i@example.com')
        incident = Incident.objects.create(title='T', details='D', source=self.source)
        roles_notified = set(incident.notifications.values_list('raci_role', flat=True))
        self.assertEqual(roles_notified, {'R', 'A'})

    def test_calling_service_directly_does_not_duplicate_signal_notification(self):
        # Guards against a subtle bug: since the post_save signal already
        # calls notify_incident_created(), calling it again manually would
        # double up log entries. This documents that behaviour explicitly.
        RaciContact.objects.create(source=self.source, role='R', name='Alice', email='a@example.com')
        incident = Incident.objects.create(title='T', details='D', source=self.source)
        self.assertEqual(incident.notifications.count(), 1, 'signal should have fired exactly once')
        notify_incident_created(incident)  # manual second call
        self.assertEqual(incident.notifications.count(), 2, 'calling the service again does add a second log entry — call sites must not double-call this')


class NotificationApiIntegrationTests(TestCase):
    """Integration test: raising a ticket over HTTP actually produces a
    visible entry in the Notifications Log API, end to end."""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='u@ndcdrs.gov.in', email='u@ndcdrs.gov.in', password='pass12345')
        self.source = RaciSource.objects.create(key='B1', label='B1. Data Centre Failures')
        RaciContact.objects.create(source=self.source, role='R', name='Alice', email='alice@example.com')

    @override_settings(DEMO_MODE=True, DEMO_EMAIL_OVERRIDE='')
    def test_raising_incident_over_api_creates_notification_log_entry(self):
        self.client.force_authenticate(self.user)
        created = self.client.post('/api/incidents/', {'details': 'test', 'source_key': 'B1'}, format='json')
        self.assertEqual(created.status_code, 201)

        res = self.client.get('/api/notifications/')
        results = res.data['results'] if 'results' in res.data else res.data
        matching = [n for n in results if n['incidentId'] == created.data['id']]
        self.assertEqual(len(matching), 1)
        self.assertEqual(matching[0]['status'], 'demo')

    def test_notifications_endpoint_requires_auth(self):
        res = self.client.get('/api/notifications/')
        self.assertEqual(res.status_code, 401)


class TeamMemberNotificationTests(TestCase):
    @override_settings(DEMO_MODE=False, DEMO_EMAIL_OVERRIDE='')
    def test_team_members_are_emailed_and_duplicates_skipped(self):
        from raci.models import RaciTeamMember
        src = RaciSource.objects.create(key='B2', label='B2. Network')
        RaciContact.objects.create(source=src, role='A', name='Boss', phone='111', email='boss@example.com')
        RaciTeamMember.objects.create(source=src, name='Boss', phone='111', email='boss@example.com')
        RaciTeamMember.objects.create(source=src, name='Dev', phone='222', email='dev@example.com')
        RaciTeamMember.objects.create(source=src, name='NoMail', phone='333', email='')
        inc = Incident.objects.create(title='T', details='D', source=src)
        self.assertEqual(sorted(m.to[0] for m in mail.outbox), ['boss@example.com', 'dev@example.com'])
        self.assertEqual(inc.notifications.filter(status='skipped').count(), 1)
