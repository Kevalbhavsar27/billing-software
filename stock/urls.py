from django.urls import path
from .views import stock_history, stock_in, stock_out, low_stock

urlpatterns = [
    path('', stock_history, name='stock_history'),
    path('in/', stock_in, name='stock_in'),
    path('out/', stock_out, name='stock_out'),
    path('low/', low_stock, name='low_stock'),
]