from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum

from sales.models import Invoice, InvoiceItem
from products.models import Product
from customers.models import Customer
from payments.models import Payment


@login_required
def sales_report(request):
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    invoices = Invoice.objects.all().order_by('-id')

    if start_date and end_date:
        invoices = invoices.filter(invoice_date__date__range=[start_date, end_date])

    total_sales = invoices.aggregate(total=Sum('grand_total'))['total'] or 0
    total_paid = invoices.aggregate(total=Sum('paid_amount'))['total'] or 0
    total_due = invoices.aggregate(total=Sum('due_amount'))['total'] or 0
    total_gst = invoices.aggregate(total=Sum('gst_amount'))['total'] or 0

    return render(request, 'reports/sales_report.html', {
        'invoices': invoices,
        'total_sales': total_sales,
        'total_paid': total_paid,
        'total_due': total_due,
        'total_gst': total_gst,
        'start_date': start_date,
        'end_date': end_date,
    })


@login_required
def due_report(request):
    invoices = Invoice.objects.exclude(payment_status='Paid').order_by('-id')

    total_due = invoices.aggregate(total=Sum('due_amount'))['total'] or 0

    return render(request, 'reports/due_report.html', {
        'invoices': invoices,
        'total_due': total_due,
    })


@login_required
def stock_report(request):
    products = Product.objects.all().order_by('stock')

    low_stock_count = 0

    for product in products:
        if product.stock <= product.minimum_stock:
            low_stock_count += 1

    return render(request, 'reports/stock_report.html', {
        'products': products,
        'low_stock_count': low_stock_count,
    })


@login_required
def customer_report(request):
    customers = Customer.objects.all().order_by('-id')

    return render(request, 'reports/customer_report.html', {
        'customers': customers,
    })


@login_required
def product_sales_report(request):
    items = InvoiceItem.objects.all().order_by('-id')

    return render(request, 'reports/product_sales_report.html', {
        'items': items,
    })


@login_required
def payment_report(request):
    payments = Payment.objects.all().order_by('-id')

    total_payment = payments.aggregate(total=Sum('amount'))['total'] or 0

    return render(request, 'reports/payment_report.html', {
        'payments': payments,
        'total_payment': total_payment,
    })