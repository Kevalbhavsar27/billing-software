from django.urls import path, include
from rest_framework.routers import DefaultRouter

from products.api_views import ProductViewSet
from customers.api_views import CustomerViewSet
from sales.api_views import InvoiceViewSet, InvoiceItemViewSet
from payments.api_views import PaymentViewSet
from stock.api_views import StockHistoryViewSet
from dashboard.api_views import dashboard_api
from reports.api_views import reports_summary_api
from expenses.api_views import ExpenseViewSet

router = DefaultRouter()

router.register('products', ProductViewSet, basename='products')
router.register('customers', CustomerViewSet, basename='customers')
router.register('invoices', InvoiceViewSet, basename='invoices')
router.register('invoice-items', InvoiceItemViewSet, basename='invoice-items')
router.register('payments', PaymentViewSet, basename='payments')
router.register('stock-history', StockHistoryViewSet, basename='stock-history')
router.register('expenses',ExpenseViewSet)
urlpatterns = [
    path('dashboard/', dashboard_api, name='dashboard_api'),
    path('reports/summary/', reports_summary_api, name='reports_summary_api'),
    path('', include(router.urls)),
]