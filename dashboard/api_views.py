from django.db.models import Sum
from django.utils import timezone

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from products.models import Product
from customers.models import Customer
from sales.models import Invoice
from payments.models import Payment


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_api(request):
    today = timezone.now().date()

    total_sales = Invoice.objects.aggregate(
        total=Sum('grand_total')
    )['total'] or 0

    today_sales = Invoice.objects.filter(
        invoice_date__date=today
    ).aggregate(
        total=Sum('grand_total')
    )['total'] or 0

    total_paid = Invoice.objects.aggregate(
        total=Sum('paid_amount')
    )['total'] or 0

    due_amount = Invoice.objects.aggregate(
        total=Sum('due_amount')
    )['total'] or 0

    low_stock_products = 0

    for product in Product.objects.filter(status=True):
        if product.stock <= product.minimum_stock:
            low_stock_products += 1

    data = {
        'total_sales': total_sales,
        'today_sales': today_sales,
        'total_paid': total_paid,
        'due_amount': due_amount,

        'total_products': Product.objects.count(),
        'total_customers': Customer.objects.count(),
        'total_invoices': Invoice.objects.count(),

        'paid_invoices': Invoice.objects.filter(payment_status='Paid').count(),
        'partial_invoices': Invoice.objects.filter(payment_status='Partial').count(),
        'unpaid_invoices': Invoice.objects.filter(payment_status='Unpaid').count(),

        'low_stock_products': low_stock_products,
        'recent_invoices': list(
            Invoice.objects.all().order_by('-id')[:5].values(
                'id',
                'invoice_number',
                'grand_total',
                'payment_status',
                'customer__name'
            )
        ),
        'recent_payments': list(
            Payment.objects.all().order_by('-id')[:5].values(
                'id',
                'invoice__invoice_number',
                'invoice__customer__name',
                'amount',
                'payment_method'
            )
        ),
    }

    return Response(data)