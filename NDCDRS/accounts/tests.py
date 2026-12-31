from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

User = get_user_model()


class UserModelTests(TestCase):
    """Unit tests for the custom User model."""

    def test_avatar_derives_initials_from_full_name(self):
        user = User.objects.create_user(
            username='alex@ndcdrs.gov.in', email='alex@ndcdrs.gov.in', password='pass12345',
            first_name='Alex', last_name='Kumar',
        )
        self.assertEqual(user.avatar, 'AK')

    def test_avatar_falls_back_to_username_when_no_name_set(self):
        user = User.objects.create_user(username='noname', email='noname@ndcdrs.gov.in', password='pass12345')
        self.assertEqual(user.avatar, 'N')

    def test_email_is_the_username_field(self):
        self.assertEqual(User.USERNAME_FIELD, 'email')

    def test_default_role_is_user(self):
        user = User.objects.create_user(username='x@ndcdrs.gov.in', email='x@ndcdrs.gov.in', password='pass12345')
        self.assertEqual(user.role, User.Role.USER)

    def test_email_must_be_unique(self):
        User.objects.create_user(username='a@ndcdrs.gov.in', email='dup@ndcdrs.gov.in', password='pass12345')
        with self.assertRaises(Exception):
            User.objects.create_user(username='b@ndcdrs.gov.in', email='dup@ndcdrs.gov.in', password='pass12345')


class SeedUsersCommandTests(TestCase):
    def test_seed_users_creates_one_of_each_role(self):
        call_command('seed_users')
        roles = set(User.objects.values_list('role', flat=True))
        self.assertEqual(roles, {'Director', 'Admin', 'Shift Incharge', 'User'})

    def test_seed_users_is_safe_to_run_twice(self):
        call_command('seed_users')
        first_count = User.objects.count()
        call_command('seed_users')
        self.assertEqual(User.objects.count(), first_count, 'running seed_users again must not create duplicates')


class EmailDomainAndEmployeeIdTests(TestCase):
    """Covers the two rules added on request: email restricted to the
    official domain, and employee_id auto-generated as a serial number."""

    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_user(
            username='admin@ndcdrs.gov.in', email='admin@ndcdrs.gov.in', password='admin123',
            role=User.Role.ADMIN,
        )
        self.client.force_authenticate(self.admin)

    def test_create_user_with_outside_domain_email_is_rejected(self):
        res = self.client.post('/api/auth/users/', {
            'email': 'someone@gmail.com', 'password': 'pass12345', 'role': 'User',
        }, format='json')
        self.assertEqual(res.status_code, 400)
        self.assertIn('email', res.data)

    def test_create_user_with_official_domain_email_succeeds(self):
        res = self.client.post('/api/auth/users/', {
            'email': 'new.hire@ndcdrs.gov.in', 'password': 'pass12345', 'role': 'User',
        }, format='json')
        self.assertEqual(res.status_code, 201, res.data)

    def test_domain_check_is_case_insensitive(self):
        res = self.client.post('/api/auth/users/', {
            'email': 'Someone@NDCDRS.GOV.IN', 'password': 'pass12345', 'role': 'User',
        }, format='json')
        self.assertEqual(res.status_code, 201, res.data)

    def test_editing_a_user_without_changing_email_is_not_re_validated(self):
        # A user created before the domain rule existed (or via /admin/)
        # should still be editable — only a *changed* email is checked.
        legacy = User.objects.create_user(username='old@old-domain.com', email='old@old-domain.com', password='x12345678')
        res = self.client.patch(f'/api/auth/users/{legacy.id}/', {'department': 'Legacy'}, format='json')
        self.assertEqual(res.status_code, 200, res.data)

    def test_employee_id_is_auto_generated_not_client_supplied(self):
        res = self.client.post('/api/auth/users/', {
            'email': 'a@ndcdrs.gov.in', 'password': 'pass12345', 'role': 'User',
            'employee_id': 'HACKED-0001',  # attempted override — must be ignored
        }, format='json')
        self.assertEqual(res.status_code, 201, res.data)
        created = User.objects.get(email='a@ndcdrs.gov.in')
        self.assertNotEqual(created.employee_id, 'HACKED-0001')
        self.assertTrue(created.employee_id.startswith('EMP-'))

    def test_employee_ids_increment_as_a_serial(self):
        first = User.objects.create_user(username='e1@ndcdrs.gov.in', email='e1@ndcdrs.gov.in', password='x12345678')
        second = User.objects.create_user(username='e2@ndcdrs.gov.in', email='e2@ndcdrs.gov.in', password='x12345678')
        n1 = int(first.employee_id.split('-')[1])
        n2 = int(second.employee_id.split('-')[1])
        self.assertEqual(n2, n1 + 1)


class AuthApiIntegrationTests(TestCase):
    """Integration tests — the full login flow a browser actually exercises."""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='admin@ndcdrs.gov.in', email='admin@ndcdrs.gov.in', password='admin123',
            first_name='Neha', last_name='Gupta', role=User.Role.ADMIN,
        )

    def test_login_with_correct_credentials_returns_tokens_and_user(self):
        res = self.client.post('/api/auth/token/', {'email': 'admin@ndcdrs.gov.in', 'password': 'admin123'}, format='json')
        self.assertEqual(res.status_code, 200)
        self.assertIn('access', res.data)
        self.assertIn('refresh', res.data)
        self.assertEqual(res.data['user']['email'], 'admin@ndcdrs.gov.in')
        self.assertEqual(res.data['user']['role'], 'Admin')

    def test_login_with_wrong_password_is_rejected(self):
        res = self.client.post('/api/auth/token/', {'email': 'admin@ndcdrs.gov.in', 'password': 'wrong'}, format='json')
        self.assertEqual(res.status_code, 401)

    def test_login_is_case_insensitive_would_fail_if_not_normalised(self):
        # Documents current behaviour: Django's default auth backend matches
        # the USERNAME_FIELD case-sensitively unless normalised. The
        # frontend lower-cases the email before sending, which is what
        # currently makes this work end-to-end.
        res = self.client.post('/api/auth/token/', {'email': 'ADMIN@ndcdrs.gov.in', 'password': 'admin123'}, format='json')
        self.assertEqual(res.status_code, 401, 'Backend does not normalise email case — frontend must lower-case before sending')

    def test_me_endpoint_requires_auth(self):
        res = self.client.get('/api/auth/me/')
        self.assertEqual(res.status_code, 401)

    def test_me_endpoint_returns_current_user(self):
        self.client.force_authenticate(self.user)
        res = self.client.get('/api/auth/me/')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['email'], 'admin@ndcdrs.gov.in')

    def test_non_admin_cannot_list_users(self):
        regular = User.objects.create_user(username='u@ndcdrs.gov.in', email='u@ndcdrs.gov.in', password='pass12345')
        self.client.force_authenticate(regular)
        res = self.client.get('/api/auth/users/')
        self.assertEqual(res.status_code, 403)

    def test_admin_can_list_users(self):
        self.client.force_authenticate(self.user)
        res = self.client.get('/api/auth/users/')
        self.assertEqual(res.status_code, 200)

    def test_admin_can_create_a_new_user(self):
        self.client.force_authenticate(self.user)
        res = self.client.post('/api/auth/users/', {
            'email': 'new.hire@ndcdrs.gov.in', 'password': 'temp12345',
            'first_name': 'New', 'last_name': 'Hire', 'role': 'User',
        }, format='json')
        self.assertEqual(res.status_code, 201, res.data)
        created = User.objects.get(email='new.hire@ndcdrs.gov.in')
        self.assertTrue(created.check_password('temp12345'), 'password must be hashed, not stored/compared raw')
        self.assertEqual(created.username, 'new.hire@ndcdrs.gov.in', 'username should default to email when not given')

    def test_create_user_without_password_fails(self):
        self.client.force_authenticate(self.user)
        res = self.client.post('/api/auth/users/', {
            'email': 'nopass@ndcdrs.gov.in', 'first_name': 'No', 'last_name': 'Pass', 'role': 'User',
        }, format='json')
        self.assertEqual(res.status_code, 400)
        self.assertIn('password', res.data)

    def test_edit_user_without_password_keeps_old_password(self):
        target = User.objects.create_user(
            username='edit.me@ndcdrs.gov.in', email='edit.me@ndcdrs.gov.in',
            password='original123', first_name='Edit', last_name='Me',
        )
        original_employee_id = target.employee_id
        self.client.force_authenticate(self.user)
        res = self.client.patch(f'/api/auth/users/{target.id}/', {
            'department': 'Network Operations',
            'employee_id': 'EMP-0099',  # attempted override — must be ignored (see EmailDomainAndEmployeeIdTests)
        }, format='json')
        self.assertEqual(res.status_code, 200, res.data)
        target.refresh_from_db()
        self.assertEqual(target.department, 'Network Operations')
        self.assertEqual(target.employee_id, original_employee_id, 'employee_id must stay server-assigned, not be overwritable via PATCH')
        self.assertTrue(target.check_password('original123'), 'password must be unchanged when not supplied')

    def test_edit_user_with_new_password_changes_it(self):
        target = User.objects.create_user(
            username='pw.change@ndcdrs.gov.in', email='pw.change@ndcdrs.gov.in', password='old12345',
        )
        self.client.force_authenticate(self.user)
        res = self.client.patch(f'/api/auth/users/{target.id}/', {'password': 'brandnew123'}, format='json')
        self.assertEqual(res.status_code, 200, res.data)
        target.refresh_from_db()
        self.assertTrue(target.check_password('brandnew123'))

    def test_admin_can_delete_a_user(self):
        target = User.objects.create_user(username='gone@ndcdrs.gov.in', email='gone@ndcdrs.gov.in', password='pass12345')
        self.client.force_authenticate(self.user)
        res = self.client.delete(f'/api/auth/users/{target.id}/')
        self.assertEqual(res.status_code, 204)
        self.assertFalse(User.objects.filter(id=target.id).exists())

    def test_created_user_full_name_is_not_blank(self):
        # Regression test for the original bug: users created via the API
        # (and, with the admin.py fix, via /admin/) must end up with a
        # non-empty name — not the "empty details" symptom that was reported.
        self.client.force_authenticate(self.user)
        res = self.client.post('/api/auth/users/', {
            'email': 'named@ndcdrs.gov.in', 'password': 'pass12345',
            'first_name': 'Sushma', 'last_name': 'K', 'role': 'User',
        }, format='json')
        self.assertEqual(res.status_code, 201, res.data)
        list_res = self.client.get('/api/auth/users/')
        created_row = next(u for u in list_res.data['results'] if u['email'] == 'named@ndcdrs.gov.in')
        self.assertEqual(created_row['name'], 'Sushma K')
        self.assertNotEqual(created_row['name'].strip(), '')

    def test_token_refresh_issues_new_access_token(self):
        login = self.client.post('/api/auth/token/', {'email': 'admin@ndcdrs.gov.in', 'password': 'admin123'}, format='json')
        refresh_token = login.data['refresh']
        res = self.client.post('/api/auth/token/refresh/', {'refresh': refresh_token}, format='json')
        self.assertEqual(res.status_code, 200)
        self.assertIn('access', res.data)
