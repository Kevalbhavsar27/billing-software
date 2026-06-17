from django.urls import path
from .views import customer_list, customer_add, customer_edit, customer_delete

urlpatterns = [
    path('', customer_list, name='customer_list'),
    path('add/', customer_add, name='customer_add'),
    path('edit/<int:id>/', customer_edit, name='customer_edit'),
    path('delete/<int:id>/', customer_delete, name='customer_delete'),
]