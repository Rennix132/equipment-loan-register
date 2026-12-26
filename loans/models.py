from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.utils import timezone


class Equipment(models.Model):
    tag = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=120)

    class Meta:
        ordering = ['tag']
        permissions = [('operate_register', 'Can operate the equipment loan register')]

    def __str__(self):
        return f'{self.tag} / {self.name}'


class Borrower(models.Model):
    code = models.CharField(max_length=32, unique=True)
    display_name = models.CharField(max_length=120)

    class Meta:
        ordering = ['display_name', 'code']

    def __str__(self):
        return f'{self.display_name} ({self.code})'


class Loan(models.Model):
    equipment = models.ForeignKey(Equipment, on_delete=models.PROTECT, related_name='loans')
    borrower = models.ForeignKey(Borrower, on_delete=models.PROTECT, related_name='loans')
    issued_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='issued_loans')
    returned_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='received_loans', null=True, blank=True)
    issued_at = models.DateTimeField(default=timezone.now)
    due_at = models.DateTimeField()
    returned_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-issued_at', '-pk']
        constraints = [
            models.UniqueConstraint(fields=['equipment'], condition=Q(returned_at__isnull=True), name='one_open_loan_per_equipment'),
            models.CheckConstraint(condition=Q(due_at__gt=F('issued_at')), name='due_after_issue'),
            models.CheckConstraint(
                condition=Q(returned_at__isnull=True, returned_by__isnull=True)
                | Q(returned_at__isnull=False, returned_by__isnull=False, returned_at__gte=F('issued_at')),
                name='complete_return_or_open',
            ),
        ]
        indexes = [models.Index(fields=['due_at'], condition=Q(returned_at__isnull=True), name='open_loan_due_index')]
