from django.contrib import admin
from .models import FinanceRecord

@admin.register(FinanceRecord)
class FinanceRecordAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'transaction_type', 'category', 'date', 'created_at')
    list_filter = ('transaction_type', 'category', 'date', 'user')
    search_fields = ('user__username', 'category', 'notes')
    date_hierarchy = 'date'
    ordering = ('-date', '-created_at')
