from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'invoice',
        'amount',
        'payment_method',
        'payment_date',
    )

    search_fields = (
        'invoice__invoice_number',
        'invoice__customer__name',
    )

    list_filter = (
        'payment_method',
        'payment_date',
    ) 