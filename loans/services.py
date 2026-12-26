import sqlite3

from django.db import IntegrityError, OperationalError, transaction
from django.utils import timezone

from .models import Loan


class LoanConflict(Exception):
    pass


class DeskBusy(Exception):
    pass


class InvalidDeadline(Exception):
    pass


def issue_equipment(*, equipment_id, borrower_id, operator_id, due_at):
    try:
        with transaction.atomic():
            now = timezone.now()
            if due_at <= now:
                raise InvalidDeadline('Choose a return deadline later than the current time.')
            return Loan.objects.create(
                equipment_id=equipment_id, borrower_id=borrower_id, issued_by_id=operator_id,
                issued_at=now, due_at=due_at,
            )
    except IntegrityError as error:
        if getattr(error.__cause__, 'sqlite_errorcode', None) == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            raise LoanConflict('This item already has an open loan.') from None
        raise
    except OperationalError as error:
        if 'database is locked' in str(error).lower():
            raise DeskBusy('The register is busy. Wait a moment and try again.') from error
        raise


def return_equipment(*, loan_id, operator_id):
    try:
        with transaction.atomic():
            changed = Loan.objects.filter(pk=loan_id, returned_at__isnull=True).update(
                returned_at=timezone.now(), returned_by_id=operator_id,
            )
            if not changed:
                raise LoanConflict('This loan has already been returned.')
    except OperationalError as error:
        if 'database is locked' in str(error).lower():
            raise DeskBusy('The register is busy. Wait a moment and try again.') from error
        raise
