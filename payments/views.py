from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from sales.models import Invoice
from .models import Payment


def update_invoice_payment_status(invoice):
    total_paid = sum(payment.amount for payment in invoice.payments.all())

    invoice.paid_amount = total_paid
    invoice.due_amount = invoice.grand_total - Decimal(total_paid)

    if invoice.due_amount <= 0:
        invoice.due_amount = 0
        invoice.payment_status = 'Paid'
    elif invoice.paid_amount > 0:
        invoice.payment_status = 'Partial'
    else:
        invoice.payment_status = 'Unpaid'

    invoice.save()


@login_required
def payment_list(request):
    query = request.GET.get('q')

    payments = Payment.objects.all().order_by('-id')

    if query:
        payments = (
            payments.filter(invoice__invoice_number__icontains=query) |
            payments.filter(invoice__customer__name__icontains=query) |
            payments.filter(invoice__customer__phone__icontains=query)
        )

    return render(request, 'payments/payment_list.html', {
        'payments': payments,
        'query': query,
    })


@login_required
def payment_add(request, invoice_id=None):
    invoices = Invoice.objects.exclude(payment_status='Paid').order_by('-id')
    selected_invoice = None

    if invoice_id:
        selected_invoice = get_object_or_404(Invoice, id=invoice_id)

    if request.method == "POST":
        invoice_id = request.POST.get('invoice')
        amount = Decimal(request.POST.get('amount') or 0)
        payment_method = request.POST.get('payment_method')
        note = request.POST.get('note')

        invoice = get_object_or_404(Invoice, id=invoice_id)

        if amount <= 0:
            messages.error(request, "Payment amount must be greater than 0")
            return redirect('payment_add')

        if amount > invoice.due_amount:
            messages.error(request, "Payment amount cannot be greater than due amount")
            return redirect('payment_add')

        Payment.objects.create(
            invoice=invoice,
            amount=amount,
            payment_method=payment_method,
            note=note,
        )

        update_invoice_payment_status(invoice)

        messages.success(request, "Payment added successfully")
        return redirect('payment_list')

    return render(request, 'payments/payment_form.html', {
        'invoices': invoices,
        'selected_invoice': selected_invoice,
    })


@login_required
def payment_delete(request, id):
    payment = get_object_or_404(Payment, id=id)
    invoice = payment.invoice

    payment.delete()
    update_invoice_payment_status(invoice)

    messages.success(request, "Payment deleted successfully")
    return redirect('payment_list')