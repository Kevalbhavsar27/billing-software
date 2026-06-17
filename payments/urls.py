from django.urls import path
from .views import payment_list, payment_add, payment_delete

urlpatterns = [
    path('', payment_list, name='payment_list'),
    path('add/', payment_add, name='payment_add'),
    path('add/<int:invoice_id>/', payment_add, name='payment_add_invoice'),
    path('delete/<int:id>/', payment_delete, name='payment_delete'),
]