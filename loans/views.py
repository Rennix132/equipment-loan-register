from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Exists, OuterRef, Q, Subquery
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from .forms import CheckoutForm
from .models import Equipment, Loan
from .services import DeskBusy, InvalidDeadline, LoanConflict, issue_equipment, return_equipment


def operator_required(view):
    @login_required
    @wraps(view)
    def protected(request, *args, **kwargs):
        if not request.user.has_perm('loans.operate_register'):
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return protected


@operator_required
@require_safe
def inventory(request):
    keyword = request.GET.get('q', '').strip()[:120]
    status = request.GET.get('status', 'all')
    if status not in ('all', 'available', 'on-loan', 'overdue'):
        status = 'all'
    now = timezone.now()
    active = Loan.objects.filter(equipment=OuterRef('pk'), returned_at__isnull=True)
    items = Equipment.objects.annotate(
        has_loan=Exists(active), open_due=Subquery(active.values('due_at')[:1]),
        open_borrower=Subquery(active.values('borrower__display_name')[:1]),
        open_code=Subquery(active.values('borrower__code')[:1]),
    )
    counts = {
        'all': items.count(),
        'available': items.filter(has_loan=False).count(),
        'borrowed': items.filter(has_loan=True).count(),
        'overdue': items.filter(open_due__lt=now).count(),
    }
    if keyword:
        items = items.filter(Q(tag__icontains=keyword) | Q(name__icontains=keyword))
    if status == 'available':
        items = items.filter(has_loan=False)
    elif status == 'on-loan':
        items = items.filter(has_loan=True)
    elif status == 'overdue':
        items = items.filter(open_due__lt=now)
    return render(request, 'loans/inventory.html', {
        'items': Paginator(items, 20).get_page(request.GET.get('page')),
        'counts': counts, 'keyword': keyword, 'status': status, 'now': now,
    })


def render_equipment(request, asset, status=200, error=None):
    records = asset.loans.select_related('borrower', 'issued_by', 'returned_by')
    return render(request, 'loans/equipment.html', {
        'asset': asset, 'active': records.filter(returned_at__isnull=True).first(),
        'history': Paginator(records.filter(returned_at__isnull=False), 20).get_page(request.GET.get('page')),
        'now': timezone.now(), 'error': error,
    }, status=status)


@operator_required
@require_safe
def equipment(request, asset_id):
    return render_equipment(request, get_object_or_404(Equipment, pk=asset_id))


@operator_required
@require_http_methods(['GET', 'POST'])
def checkout(request, asset_id):
    asset = get_object_or_404(Equipment, pk=asset_id)
    form = CheckoutForm(request.POST if request.method == 'POST' else None)
    status = 200
    if request.method == 'GET' and asset.loans.filter(returned_at__isnull=True).exists():
        return render_equipment(request, asset, 409, 'This item already has an open loan.')
    if request.method == 'POST':
        status = 400
        if form.is_valid():
            try:
                issue_equipment(
                    equipment_id=asset.pk, borrower_id=form.cleaned_data['borrower'].pk,
                    operator_id=request.user.pk, due_at=form.cleaned_data['due_at'],
                )
            except InvalidDeadline as error:
                form.add_error('due_at', str(error))
            except LoanConflict as error:
                form.add_error(None, str(error))
                status = 409
            except DeskBusy as error:
                form.add_error(None, str(error))
                status = 503
            else:
                messages.success(request, f'{asset.tag} checked out.')
                return redirect('equipment', asset_id=asset.pk)
    return render(request, 'loans/checkout.html', {
        'asset': asset, 'form': form, 'lab_zone': timezone.get_current_timezone_name(),
    }, status=status)


@operator_required
@require_POST
def checkin(request, loan_id):
    loan = get_object_or_404(Loan.objects.select_related('equipment'), pk=loan_id)
    try:
        return_equipment(loan_id=loan.pk, operator_id=request.user.pk)
    except LoanConflict as error:
        return render_equipment(request, loan.equipment, 409, str(error))
    except DeskBusy as error:
        return render_equipment(request, loan.equipment, 503, str(error))
    messages.success(request, f'{loan.equipment.tag} returned.')
    return redirect('equipment', asset_id=loan.equipment_id)
