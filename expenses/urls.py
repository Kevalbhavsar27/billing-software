from django.urls import path

from .views import *

urlpatterns = [

    path('',expense_list,name='expense_list'),
    path('add/',expense_add,name='expense_add'),
    path('edit/<int:id>/',expense_edit,name='expense_edit'),
    path('delete/<int:id>/',expense_delete,name='expense_delete'),
]