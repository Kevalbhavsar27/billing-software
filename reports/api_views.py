from django.db.models import Sum

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from sales.models import Invoice
from payments.models import Payment
from products.models import Product
from customers.models import Customer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def reports_summary_api(request):
    total_sales = Invoice.objects.aggregate(total=Sum('grand_total'))['total'] or 0
    total_paid = Invoice.objects.aggregate(total=Sum('paid_amount'))['total'] or 0
    total_due = Invoice.objects.aggregate(total=Sum('due_amount'))['total'] or 0
    total_gst = Invoice.objects.aggregate(total=Sum('gst_amount'))['total'] or 0
    total_payment = Payment.objects.aggregate(total=Sum('amount'))['total'] or 0

    return Response({
        'total_sales': total_sales,
        'total_paid': total_paid,
        'total_due': total_due,
        'total_gst': total_gst,
        'total_payment': total_payment,
        'total_products': Product.objects.count(),
        'total_customers': Customer.objects.count(),
        'total_invoices': Invoice.objects.count(),
    })