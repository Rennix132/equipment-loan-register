from datetime import timedelta
from secrets import token_urlsafe

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from loans.models import Borrower, Equipment, Loan


class Command(BaseCommand):
    help = 'Seed a local development database with synthetic equipment, borrowers and loans.'

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError('The synthetic seed command requires development mode.')
        with transaction.atomic():
            group, _ = Group.objects.get_or_create(name='Equipment operators')
            group.permissions.add(Permission.objects.get(content_type__app_label='loans', codename='operate_register'))
            operator, created = get_user_model().objects.get_or_create(username='demo-operator')
            password = None
            if created:
                password = token_urlsafe(14)
                operator.set_password(password)
                operator.save(update_fields=['password'])
            operator.groups.add(group)
            assets = {}
            for tag, name in (
                ('CAM-001', 'Canon EOS R50 camera'), ('CAM-002', 'Sony a6400 camera'),
                ('CAM-003', 'Panasonic Lumix camera'), ('KIT-001', 'Portable LED lighting kit'),
                ('LAP-001', 'Dell Latitude laptop'), ('LAP-002', 'Lenovo ThinkPad laptop'),
                ('MIC-001', 'Rode Wireless GO microphone'), ('MIC-002', 'Shure USB microphone'),
                ('TRI-001', 'Manfrotto tripod'), ('TRI-002', 'Compact travel tripod'),
                ('VID-001', 'HDMI capture device'), ('AUD-001', 'Zoom H5 recorder'),
            ):
                assets[tag], _ = Equipment.objects.get_or_create(tag=tag, defaults={'name': name})
            borrowers = []
            for number in range(1, 5):
                borrower, _ = Borrower.objects.get_or_create(
                    code=f'DEMO-{number:03}', defaults={'display_name': f'Demo Borrower {number}'},
                )
                borrowers.append(borrower)
            now = timezone.now()
            for tag, borrower, deadline, done in (
                ('CAM-002', borrowers[0], now + timedelta(days=1), False),
                ('LAP-001', borrowers[1], now - timedelta(hours=2), False),
                ('MIC-001', borrowers[2], now - timedelta(days=1), False),
                ('TRI-001', borrowers[3], now - timedelta(days=2), True),
            ):
                asset = assets[tag]
                if not asset.loans.exists():
                    Loan.objects.create(
                        equipment=asset, borrower=borrower, issued_by=operator,
                        issued_at=now - timedelta(days=3), due_at=deadline,
                        returned_at=now - timedelta(days=2) if done else None,
                        returned_by=operator if done else None,
                    )
        self.stdout.write(self.style.SUCCESS('Synthetic demo ready. Username: demo-operator'))
        if password:
            self.stdout.write(f'Local demo password: {password}')
        else:
            self.stdout.write('Use the existing demo password or run manage.py changepassword demo-operator.')
