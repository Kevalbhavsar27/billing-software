from decimal import Decimal
from io import BytesIO

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse

from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

from stock.models import StockHistory
from customers.models import Customer
from products.models import Product
from dashboard.models import CompanySetting
from accounts.utils import get_user_branch

from .models import Invoice, InvoiceItem


def generate_invoice_number():
    setting = CompanySetting.objects.first()

    if setting:
        prefix = setting.invoice_prefix
    else:
        prefix = "INV"

    last_invoice = Invoice.objects.all().order_by('-id').first()

    if last_invoice:
        last_id = last_invoice.id + 1
    else:
        last_id = 1

    return prefix + "-" + str(last_id).zfill(5)


@login_required
def invoice_create(request):
    branch = get_user_branch(request.user)

    if request.user.is_superuser:
        customers = Customer.objects.filter(status=True)
        products = Product.objects.filter(status=True)
    else:
        customers = Customer.objects.filter(branch=branch, status=True)
        products = Product.objects.filter(branch=branch, status=True)

    if request.method == "POST":
        customer_id = request.POST.get('customer')
        discount = Decimal(request.POST.get('discount') or 0)
        paid_amount = Decimal(request.POST.get('paid_amount') or 0)
        notes = request.POST.get('notes')

        product_ids = request.POST.getlist('product[]')
        quantities = request.POST.getlist('quantity[]')

        if not customer_id:
            messages.error(request, "Please select customer")
            return redirect('invoice_create')

        if not product_ids:
            messages.error(request, "Please select at least one product")
            return redirect('invoice_create')

        if request.user.is_superuser:
            customer = get_object_or_404(Customer, id=customer_id)
        else:
            customer = get_object_or_404(Customer, id=customer_id, branch=branch)

        invoice = Invoice.objects.create(
            branch=branch,
            invoice_number=generate_invoice_number(),
            customer=customer,
            discount=discount,
            paid_amount=paid_amount,
            notes=notes,
        )

        subtotal = Decimal(0)
        total_gst = Decimal(0)

        for index in range(len(product_ids)):
            product_id = product_ids[index]
            quantity_value = quantities[index]

            if not product_id or not quantity_value:
                continue

            if request.user.is_superuser:
                product = get_object_or_404(Product, id=product_id)
            else:
                product = get_object_or_404(Product, id=product_id, branch=branch)

            quantity = int(quantity_value)

            if quantity <= 0:
                continue

            if product.stock < quantity:
                invoice.delete()
                messages.error(
                    request,
                    f"Not enough stock for {product.name}. Available stock: {product.stock}"
                )
                return redirect('invoice_create')

            price = product.price
            item_subtotal = price * quantity
            item_gst = item_subtotal * product.gst_percentage / 100
            item_total = item_subtotal + item_gst

            InvoiceItem.objects.create(
                invoice=invoice,
                product=product,
                quantity=quantity,
                price=price,
                gst_percentage=product.gst_percentage,
                gst_amount=item_gst,
                total=item_total,
            )

            subtotal += item_subtotal
            total_gst += item_gst

            previous_stock = product.stock
            product.stock -= quantity
            product.save()

            StockHistory.objects.create(
                product=product,
                stock_type='SALE',
                quantity=quantity,
                previous_stock=previous_stock,
                current_stock=product.stock,
                note=f"Stock reduced from invoice {invoice.invoice_number}"
            )

        grand_total = subtotal + total_gst - discount
        due_amount = grand_total - paid_amount

        if due_amount <= 0:
            payment_status = 'Paid'
            due_amount = Decimal(0)
        elif paid_amount > 0:
            payment_status = 'Partial'
        else:
            payment_status = 'Unpaid'

        invoice.subtotal = subtotal
        invoice.gst_amount = total_gst
        invoice.grand_total = grand_total
        invoice.due_amount = due_amount
        invoice.payment_status = payment_status
        invoice.save()

        messages.success(request, "Invoice created successfully")
        return redirect('invoice_detail', id=invoice.id)

    return render(request, 'sales/invoice_create.html', {
        'customers': customers,
        'products': products,
    })


@login_required
def invoice_list(request):
    query = request.GET.get('q')
    branch = get_user_branch(request.user)

    if request.user.is_superuser:
        invoices = Invoice.objects.all().order_by('-id')
    else:
        invoices = Invoice.objects.filter(branch=branch).order_by('-id')

    if query:
        invoices = (
            invoices.filter(invoice_number__icontains=query) |
            invoices.filter(customer__name__icontains=query) |
            invoices.filter(customer__phone__icontains=query)
        )

    return render(request, 'sales/invoice_list.html', {
        'invoices': invoices,
        'query': query,
    })


@login_required
def invoice_detail(request, id):
    branch = get_user_branch(request.user)

    if request.user.is_superuser:
        invoice = get_object_or_404(Invoice, id=id)
    else:
        invoice = get_object_or_404(Invoice, id=id, branch=branch)

    company = CompanySetting.objects.first()

    return render(request, 'sales/invoice_detail.html', {
        'invoice': invoice,
        'company': company,
    })


@login_required
def invoice_delete(request, id):
    branch = get_user_branch(request.user)

    if request.user.is_superuser:
        invoice = get_object_or_404(Invoice, id=id)
    else:
        invoice = get_object_or_404(Invoice, id=id, branch=branch)

    for item in invoice.items.all():
        product = item.product
        previous_stock = product.stock
        product.stock += item.quantity
        product.save()

        StockHistory.objects.create(
            product=product,
            stock_type='RETURN',
            quantity=item.quantity,
            previous_stock=previous_stock,
            current_stock=product.stock,
            note=f"Stock restored from deleted invoice {invoice.invoice_number}"
        )

    invoice.delete()

    messages.success(request, "Invoice deleted and stock restored")
    return redirect('invoice_list')


@login_required
def invoice_pdf(request, id):
    branch = get_user_branch(request.user)

    if request.user.is_superuser:
        invoice = get_object_or_404(Invoice, id=id)
    else:
        invoice = get_object_or_404(Invoice, id=id, branch=branch)

    company = CompanySetting.objects.first()

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )

    elements = []
    styles = getSampleStyleSheet()

    elements.append(
        Paragraph(
            f"<b>INVOICE - {invoice.invoice_number}</b>",
            styles['Title']
        )
    )

    elements.append(Spacer(1, 20))

    if company:
        company_info = Paragraph(
            f"""
            <b>{company.company_name}</b><br/>
            {company.address}<br/>
            Phone: {company.phone}<br/>
            Email: {company.email or '-'}<br/>
            GST No: {company.gst_number or '-'}
            """,
            styles['Normal']
        )
    else:
        company_info = Paragraph(
            """
            <b>Smart Billing Pro</b><br/>
            Surat, Gujarat<br/>
            Phone: +91 9999999999<br/>
            Email: info@smartbilling.com
            """,
            styles['Normal']
        )

    elements.append(company_info)
    elements.append(Spacer(1, 20))

    customer_info = Paragraph(
        f"""
        <b>Customer Details</b><br/>
        Name: {invoice.customer.name}<br/>
        Phone: {invoice.customer.phone}<br/>
        Email: {invoice.customer.email or '-'}<br/>
        Date: {invoice.invoice_date.strftime('%d-%m-%Y')}
        """,
        styles['Normal']
    )

    elements.append(customer_info)
    elements.append(Spacer(1, 20))

    data = [
        ['Product', 'Qty', 'Price', 'GST%', 'GST Amount', 'Total']
    ]

    for item in invoice.items.all():
        data.append([
            item.product.name,
            str(item.quantity),
            f"Rs. {item.price}",
            f"{item.gst_percentage}%",
            f"Rs. {item.gst_amount}",
            f"Rs. {item.total}",
        ])

    table = Table(data, repeatRows=1)

    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.black),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
        ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 20))

    summary = Table([
        ['Subtotal', f'Rs. {invoice.subtotal}'],
        ['GST Amount', f'Rs. {invoice.gst_amount}'],
        ['Discount', f'Rs. {invoice.discount}'],
        ['Grand Total', f'Rs. {invoice.grand_total}'],
        ['Paid Amount', f'Rs. {invoice.paid_amount}'],
        ['Due Amount', f'Rs. {invoice.due_amount}'],
        ['Payment Status', invoice.payment_status],
    ])

    summary.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 0), (-1, -1), colors.beige),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
    ]))

    elements.append(summary)

    if company and company.terms_conditions:
        elements.append(Spacer(1, 20))
        elements.append(
            Paragraph(
                f"<b>Terms & Conditions:</b><br/>{company.terms_conditions}",
                styles['Normal']
            )
        )

    elements.append(Spacer(1, 30))

    elements.append(
        Paragraph(
            "<b>Thank you for your business.</b>",
            styles['Heading3']
        )
    )

    elements.append(Spacer(1, 40))

    elements.append(
        Paragraph(
            "Authorized Signature",
            styles['Normal']
        )
    )

    pdf.build(elements)

    pdf_data = buffer.getvalue()
    buffer.close()

    response = HttpResponse(
        pdf_data,
        content_type='application/pdf'
    )

    response['Content-Disposition'] = f'attachment; filename="{invoice.invoice_number}.pdf"'

    return response