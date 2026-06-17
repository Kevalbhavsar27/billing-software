from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'sku',
        'category',
        'price',
        'stock',
        'gst_percentage',
        'status',
    )

    search_fields = ('name', 'sku', 'barcode', 'category')

    list_filter = ('status', 'category', 'created_date')