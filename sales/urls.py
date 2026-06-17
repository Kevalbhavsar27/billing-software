from django.urls import path
from sales.views import *

urlpatterns = [
    path('invoice/create/', invoice_create, name='invoice_create'),
    path('invoice/list/', invoice_list, name='invoice_list'),
    path('invoice/<int:id>/', invoice_detail, name='invoice_detail'),
    path('invoice/delete/<int:id>/', invoice_delete, name='invoice_delete'),
    path('invoice/pdf/<int:id>/',invoice_pdf,name='invoice_pdf'),
]