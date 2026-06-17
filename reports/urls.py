from django.urls import path
from .views import *

urlpatterns = [
    path('sales/', sales_report, name='sales_report'),
    path('due/', due_report, name='due_report'),
    path('stock/', stock_report, name='stock_report'),
    path('customers/', customer_report, name='customer_report'),
    path('product-sales/', product_sales_report, name='product_sales_report'),
    path('payments/', payment_report, name='payment_report'),
]