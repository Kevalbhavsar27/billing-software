from django.contrib import admin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'phone',
        'email',
        'gst_number',
        'city',
        'status',
    )

    search_fields = ('name', 'phone', 'email', 'gst_number')
    list_filter = ('status', 'city', 'state')