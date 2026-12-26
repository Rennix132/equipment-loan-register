from django.contrib import admin

from .models import Borrower, Equipment

admin.site.site_header = 'Equipment Loan Register administration'


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ['tag', 'name']
    search_fields = ['tag', 'name']


@admin.register(Borrower)
class BorrowerAdmin(admin.ModelAdmin):
    list_display = ['code', 'display_name']
    search_fields = ['code', 'display_name']
