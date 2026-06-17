from django.contrib import admin
from .models import StockHistory


@admin.register(StockHistory)
class StockHistoryAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'product',
        'stock_type',
        'quantity',
        'previous_stock',
        'current_stock',
        'created_date',
    )

    search_fields = (
        'product__name',
        'product__sku',
    )

    list_filter = (
        'stock_type',
        'created_date',
    )