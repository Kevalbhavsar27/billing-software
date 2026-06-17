from django.contrib import admin
from .models import Invoice, InvoiceItem


class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 0


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'invoice_number',
        'customer',
        'grand_total',
        'paid_amount',
        'due_amount',
        'payment_status',
        'invoice_date',
    )

    search_fields = (
        'invoice_number',
        'customer__name',
        'customer__phone',
    )

    list_filter = (
        'payment_status',
        'invoice_date',
    )

    inlines = [InvoiceItemInline]


@admin.register(InvoiceItem)
class InvoiceItemAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'invoice',
        'product',
        'quantity',
        'price',
        'gst_percentage',
        'total',
    )