from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone as datetime_timezone
from threading import Barrier
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.db import IntegrityError, close_old_connections, connections, transaction
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .models import Borrower, Equipment, Loan
from .services import LoanConflict, issue_equipment


class DeskWorkflowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model()
        cls.operator = users.objects.create_user('operator', password='test-operator-456')
        cls.operator.user_permissions.add(Permission.objects.get(codename='operate_register'))
        cls.other = users.objects.create_user('reader')
        cls.admin = users.objects.create_superuser('administrator', password='test-admin-456')
        cls.asset = Equipment.objects.create(tag='CAM-001', name='Camera')
        cls.borrower = Borrower.objects.create(code='DEMO-01', display_name='Demo Borrower')

    def setUp(self):
        self.inventory_url = reverse('inventory')
        self.checkout_url = reverse('checkout', args=[self.asset.pk])
        self.equipment_url = reverse('equipment', args=[self.asset.pk])
        self.due = (timezone.localtime() + timedelta(days=2)).strftime('%Y-%m-%dT%H:%M')

    def checkout(self, **overrides):
        payload = {'borrower': self.borrower.pk, 'due_at': self.due}
        payload.update(overrides)
        return self.client.post(self.checkout_url, payload)

    def test_at01_anonymous_cannot_read_or_write(self):
        self.assertRedirects(self.client.get(self.inventory_url), '/login/?next=/', fetch_redirect_response=False)
        self.assertEqual(self.checkout().status_code, 302)
        self.assertFalse(Loan.objects.exists())

    def test_at01_nonoperator_cannot_read_or_write(self):
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.inventory_url).status_code, 403)
        self.assertEqual(self.checkout().status_code, 403)
        self.assertFalse(Loan.objects.exists())

    def test_at01_operator_login_and_admin_boundary(self):
        result = self.client.post(reverse('login'), {'username': 'operator', 'password': 'test-operator-456'})
        self.assertRedirects(result, self.inventory_url)
        self.assertEqual(self.client.get(reverse('admin:auth_user_changelist')).status_code, 302)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('admin:auth_user_changelist')).status_code, 200)

    def test_at02_inventory_search_filters_and_unique_identifiers(self):
        Equipment.objects.create(tag='MIC-003', name='Microphone')
        self.client.force_login(self.operator)
        response = self.client.get(self.inventory_url, {'q': 'CAM-001', 'status': 'available'})
        self.assertContains(response, 'Camera')
        self.assertNotContains(response, 'Microphone')
        for model, values in ((Equipment, {'tag': self.asset.tag, 'name': 'Other'}),
                              (Borrower, {'code': self.borrower.code, 'display_name': 'Other'})):
            with self.subTest(model=model), self.assertRaises(IntegrityError), transaction.atomic():
                model.objects.create(**values)

    def test_at03_checkout_and_return_end_to_end(self):
        self.client.force_login(self.operator)
        self.assertRedirects(self.checkout(), self.equipment_url)
        loan = Loan.objects.get()
        self.assertEqual(loan.issued_by, self.operator)
        self.assertEqual(loan.borrower, self.borrower)
        self.assertContains(self.client.get(self.equipment_url), 'Confirm return')
        return_url = reverse('checkin', args=[loan.pk])
        self.assertEqual(self.client.get(return_url).status_code, 405)
        self.assertRedirects(self.client.post(return_url), self.equipment_url)
        loan.refresh_from_db()
        self.assertEqual(loan.returned_by, self.operator)
        self.assertIsNotNone(loan.returned_at)
        response = self.client.get(self.equipment_url)
        self.assertContains(response, 'Check out equipment')
        self.assertContains(response, self.borrower.display_name)
        self.assertEqual(self.client.post(return_url).status_code, 409)
        self.assertRedirects(self.checkout(), self.equipment_url)
        self.assertEqual(Loan.objects.count(), 2)

    def test_at04_invalid_checkout_and_duplicate_are_rejected(self):
        self.client.force_login(self.operator)
        self.assertEqual(self.checkout(borrower=99999).status_code, 400)
        self.assertEqual(self.checkout(due_at='2020-01-01T15:00').status_code, 400)
        self.assertFalse(Loan.objects.exists())
        self.assertEqual(self.checkout().status_code, 302)
        self.assertContains(self.checkout(), 'already has an open loan', status_code=409)
        self.assertEqual(Loan.objects.count(), 1)

    def test_at04_database_rejects_a_second_open_row_without_the_view(self):
        values = dict(equipment=self.asset, borrower=self.borrower, issued_by=self.operator,
                      due_at=timezone.now() + timedelta(days=1))
        Loan.objects.create(**values)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Loan.objects.create(**values)
        self.assertEqual(Loan.objects.filter(returned_at__isnull=True).count(), 1)

    def test_at05_overdue_exact_boundary_and_returned_exclusion(self):
        reference = datetime(2026, 12, 15, 9, tzinfo=datetime_timezone.utc)
        conditions = [('past', -1, False), ('exact', 0, False), ('future', 1, False), ('closed', -1, True)]
        for name, offset, closed in conditions:
            item = Equipment.objects.create(tag=name, name=f'case-{name}')
            Loan.objects.create(
                equipment=item, borrower=self.borrower, issued_by=self.operator,
                issued_at=reference - timedelta(days=2), due_at=reference + timedelta(seconds=offset),
                returned_at=reference if closed else None, returned_by=self.operator if closed else None,
            )
        self.client.force_login(self.operator)
        with patch('loans.views.timezone.now', return_value=reference):
            response = self.client.get(self.inventory_url, {'status': 'overdue'})
        self.assertContains(response, 'case-past')
        self.assertContains(response, self.borrower.code)
        for name in ('exact', 'future', 'closed'):
            self.assertNotContains(response, f'case-{name}')

    def test_at06_mutations_require_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.operator)
        payload = {'borrower': self.borrower.pk, 'due_at': self.due}
        self.assertEqual(client.post(self.checkout_url, payload).status_code, 403)
        client.get(self.checkout_url)
        payload['csrfmiddlewaretoken'] = client.cookies['csrftoken'].value
        self.assertEqual(client.post(self.checkout_url, payload).status_code, 302)
        self.assertEqual(Loan.objects.count(), 1)


class CheckoutConcurrencyTests(TransactionTestCase):
    def test_at07_two_operators_twenty_parallel_attempts(self):
        borrower = Borrower.objects.create(code='DEMO-RACE', display_name='Race borrower')
        operators = [get_user_model().objects.create_user(f'race-{i}').pk for i in (1, 2)]
        passed = 0
        with ThreadPoolExecutor(max_workers=2) as pool:
            for trial in range(1, 21):
                asset = Equipment.objects.create(tag=f'RACE-{trial:02}', name='Synthetic item')
                deadline = timezone.now() + timedelta(days=1)
                start = Barrier(2, timeout=10)

                def attempt(operator_id):
                    close_old_connections()
                    try:
                        start.wait()
                        issue_equipment(equipment_id=asset.pk, borrower_id=borrower.pk, operator_id=operator_id, due_at=deadline)
                        return 'created'
                    except LoanConflict:
                        return 'conflict'
                    finally:
                        connections.close_all()

                futures = [pool.submit(attempt, operator_id) for operator_id in operators]
                outcomes = sorted(future.result(timeout=15) for future in futures)
                self.assertEqual(outcomes, ['conflict', 'created'], f'Trial {trial}')
                self.assertEqual(Loan.objects.filter(equipment=asset, returned_at__isnull=True).count(), 1)
                self.assertEqual(Loan.objects.filter(equipment=asset).count(), 1)
                passed += 1
        print(f'POC_RESULT trials=20 passed={passed} accepted={passed} rejected={passed} unexpected=0', flush=True)
