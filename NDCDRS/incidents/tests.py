from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from raci.models import RaciContact, RaciSource
from .models import Incident

User = get_user_model()


class IncidentModelTests(TestCase):
    """Unit tests for ticket-ID generation and model behaviour."""

    def test_first_ticket_gets_expected_starting_number(self):
        incident = Incident.objects.create(title='Test', details='...')
        self.assertEqual(incident.ticket_id, 'INC-2457')

    def test_ticket_ids_increment_and_stay_unique(self):
        first = Incident.objects.create(title='One', details='...')
        second = Incident.objects.create(title='Two', details='...')
        third = Incident.objects.create(title='Three', details='...')
        ids = {first.ticket_id, second.ticket_id, third.ticket_id}
        self.assertEqual(len(ids), 3, 'Ticket IDs must be unique')

    def test_ticket_id_is_not_regenerated_on_update(self):
        incident = Incident.objects.create(title='Test', details='...')
        original_id = incident.ticket_id
        incident.status = Incident.Status.RESOLVED
        incident.save()
        incident.refresh_from_db()
        self.assertEqual(incident.ticket_id, original_id)

    def test_default_status_is_open(self):
        incident = Incident.objects.create(title='Test', details='...')
        self.assertEqual(incident.status, Incident.Status.OPEN)

    def test_source_deletion_does_not_delete_incident(self):
        source = RaciSource.objects.create(key='B1', label='B1')
        incident = Incident.objects.create(title='Test', details='...', source=source)
        source.delete()
        incident.refresh_from_db()
        self.assertIsNone(incident.source)


class IncidentApiIntegrationTests(TestCase):
    """Integration tests: full request cycle for raising and reading tickets."""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='user@ndcdrs.gov.in', email='user@ndcdrs.gov.in', password='pass12345',
            first_name='Alex', last_name='Kumar',
        )
        self.source = RaciSource.objects.create(key='B1', label='B1. Data Centre Failures')
        RaciContact.objects.create(source=self.source, role='R', name='Sh. Manoj, CPWD', phone='+91 89709 16538')
        RaciContact.objects.create(source=self.source, role='A', name='Smt. Nancy Johns', phone='+91 94959 48309')

    def test_create_incident_requires_authentication(self):
        res = self.client.post('/api/incidents/', {'details': 'test', 'source_key': 'B1'}, format='json')
        self.assertEqual(res.status_code, 401)

    def test_create_incident_happy_path(self):
        self.client.force_authenticate(self.user)
        res = self.client.post('/api/incidents/', {
            'details': 'UPS backup failed, running on generator',
            'source_key': 'B1',
            'priority': 'Critical',
        }, format='json')
        self.assertEqual(res.status_code, 201, res.data)
        self.assertTrue(res.data['id'].startswith('INC-'))
        self.assertEqual(res.data['category'], 'B1. Data Centre Failures')
        self.assertEqual(res.data['reporter'], 'Alex Kumar')
        self.assertEqual(res.data['priority'], 'Critical')

    def test_create_incident_auto_fills_vendor_from_responsible_contact(self):
        self.client.force_authenticate(self.user)
        res = self.client.post('/api/incidents/', {'details': 'test', 'source_key': 'B1'}, format='json')
        self.assertEqual(res.data['vendor'], 'Sh. Manoj, CPWD')

    def test_create_incident_derives_title_from_details_when_not_given(self):
        self.client.force_authenticate(self.user)
        long_details = 'A' * 80
        res = self.client.post('/api/incidents/', {'details': long_details, 'source_key': 'B1'}, format='json')
        self.assertEqual(res.status_code, 201)
        self.assertTrue(res.data['title'].endswith('…'))
        self.assertLessEqual(len(res.data['title']), 51)

    def test_create_incident_with_unknown_source_key_fails_cleanly(self):
        self.client.force_authenticate(self.user)
        res = self.client.post('/api/incidents/', {'details': 'test', 'source_key': 'NOT-A-REAL-KEY'}, format='json')
        self.assertEqual(res.status_code, 400)

    def test_create_incident_without_source_key_fails(self):
        self.client.force_authenticate(self.user)
        res = self.client.post('/api/incidents/', {'details': 'test'}, format='json')
        self.assertEqual(res.status_code, 400)

    def test_list_incidents_newest_first(self):
        self.client.force_authenticate(self.user)
        self.client.post('/api/incidents/', {'details': 'first', 'source_key': 'B1'}, format='json')
        self.client.post('/api/incidents/', {'details': 'second', 'source_key': 'B1'}, format='json')
        res = self.client.get('/api/incidents/')
        results = res.data['results'] if 'results' in res.data else res.data
        self.assertEqual(results[0]['details'], 'second')

    def test_incident_detail_lookup_by_ticket_id(self):
        self.client.force_authenticate(self.user)
        created = self.client.post('/api/incidents/', {'details': 'test', 'source_key': 'B1'}, format='json')
        ticket_id = created.data['id']
        res = self.client.get(f'/api/incidents/{ticket_id}/')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['id'], ticket_id)
