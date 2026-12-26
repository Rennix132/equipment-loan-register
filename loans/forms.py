from django import forms

from .models import Borrower


class CheckoutForm(forms.Form):
    borrower = forms.ModelChoiceField(queryset=Borrower.objects.all(), empty_label='Choose a borrower')
    due_at = forms.DateTimeField(
        label='Return deadline',
        input_formats=['%Y-%m-%dT%H:%M'],
        widget=forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local'}),
    )
