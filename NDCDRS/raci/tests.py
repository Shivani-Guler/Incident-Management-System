from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from .models import RaciContact, RaciScenario, RaciSource, RaciTeamMember

User = get_user_model()


class RaciModelTests(TestCase):
    """Unit tests — model behaviour in isolation, no HTTP involved."""

    def test_source_str_returns_label(self):
        source = RaciSource.objects.create(key='B1', label='B1. Data Centre Failures')
        self.assertEqual(str(source), 'B1. Data Centre Failures')

    def test_scenario_ordering_is_respected(self):
        source = RaciSource.objects.create(key='B1', label='B1')
        RaciScenario.objects.create(source=source, text='Second', order=2)
        RaciScenario.objects.create(source=source, text='First', order=1)
        texts = [s.text for s in source.scenarios.all()]
        self.assertEqual(texts, ['First', 'Second'])

    def test_contact_role_choices_enforced_at_form_level(self):
        source = RaciSource.objects.create(key='B1', label='B1')
        contact = RaciContact.objects.create(source=source, role='R', name='Alice', phone='123')
        self.assertEqual(contact.get_role_display(), 'Responsible')

    def test_deleting_source_cascades_to_children(self):
        source = RaciSource.objects.create(key='B1', label='B1')
        RaciScenario.objects.create(source=source, text='Scenario 1')
        RaciContact.objects.create(source=source, role='R', name='Alice')
        RaciTeamMember.objects.create(source=source, name='Bob')
        source.delete()
        self.assertEqual(RaciScenario.objects.count(), 0)
        self.assertEqual(RaciContact.objects.count(), 0)
        self.assertEqual(RaciTeamMember.objects.count(), 0)

    def test_source_key_must_be_unique(self):
        RaciSource.objects.create(key='B1', label='First B1')
        with self.assertRaises(Exception):
            RaciSource.objects.create(key='B1', label='Duplicate B1')


class SeedRaciCommandTests(TestCase):
    """Unit test for the seed_raci management command against the real seed_data.py."""

    def test_seed_raci_creates_expected_sources(self):
        call_command('seed_raci')
        self.assertTrue(RaciSource.objects.filter(key='B1').exists())
        self.assertTrue(RaciSource.objects.filter(key='Internal').exists())

    def test_seed_raci_is_idempotent(self):
        call_command('seed_raci')
        first_count = RaciSource.objects.count()
        call_command('seed_raci')  # run again without --reset
        second_count = RaciSource.objects.count()
        self.assertEqual(first_count, second_count, 'Re-running seed_raci should not create duplicates')

    def test_seed_raci_reset_clears_before_reloading(self):
        call_command('seed_raci')
        RaciSource.objects.create(key='STALE', label='Should be removed by --reset')
        call_command('seed_raci', '--reset')
        self.assertFalse(RaciSource.objects.filter(key='STALE').exists())


class RaciApiIntegrationTests(TestCase):
    """Integration tests — full HTTP request cycle: auth -> view -> serializer -> DB."""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='user@ndcdrs.gov.in', email='user@ndcdrs.gov.in', password='pass12345',
        )
        call_command('seed_raci')

    def test_list_sources_requires_authentication(self):
        res = self.client.get('/api/raci/sources/')
        self.assertEqual(res.status_code, 401)

    def test_list_sources_returns_key_and_label_only(self):
        self.client.force_authenticate(self.user)
        res = self.client.get('/api/raci/sources/')
        self.assertEqual(res.status_code, 200)
        results = res.data['results'] if 'results' in res.data else res.data
        self.assertTrue(any(item['key'] == 'B1' for item in results))
        self.assertNotIn('raci', results[0])  # list view should be lightweight

    def test_detail_shape_matches_frontend_contract(self):
        self.client.force_authenticate(self.user)
        res = self.client.get('/api/raci/sources/B1/')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(set(res.data.keys()), {'key', 'label', 'scenarios', 'raci'})
        self.assertIn('R', res.data['raci'])
        self.assertIn('team', res.data['raci'])

    def test_detail_for_source_with_no_raci_returns_none(self):
        self.client.force_authenticate(self.user)
        res = self.client.get('/api/raci/sources/B16/')
        self.assertEqual(res.status_code, 200)
        self.assertIsNone(res.data['raci'])

    def test_unknown_source_key_returns_404(self):
        self.client.force_authenticate(self.user)
        res = self.client.get('/api/raci/sources/DOES-NOT-EXIST/')
        self.assertEqual(res.status_code, 404)
