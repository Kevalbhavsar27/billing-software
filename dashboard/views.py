from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone

from branches.models import Branch
from products.models import Product
from customers.models import Customer
from sales.models import Invoice
from payments.models import Payment
from dashboard.models import CompanySetting
from accounts.utils import get_user_branch, get_user_role


@login_required
def dashboard_view(request):
    today = timezone.now().date()

    selected_branch_id = request.session.get('selected_branch_id')

    if request.user.is_superuser:
        if selected_branch_id:
            branch = Branch.objects.filter(id=selected_branch_id).first()
        else:
            branch = None
    else:
        branch = get_user_branch(request.user)

    if branch:
        products = Product.objects.filter(branch=branch)
        customers = Customer.objects.filter(branch=branch)
        invoices = Invoice.objects.filter(branch=branch)
    else:
        products = Product.objects.all()
        customers = Customer.objects.all()
        invoices = Invoice.objects.all()

    payments = Payment.objects.filter(invoice__in=invoices)

    total_products = products.count()
    total_customers = customers.count()
    total_invoices = invoices.count()

    total_sales = invoices.aggregate(total=Sum('grand_total'))['total'] or 0
    today_sales = invoices.filter(invoice_date__date=today).aggregate(total=Sum('grand_total'))['total'] or 0
    total_paid = invoices.aggregate(total=Sum('paid_amount'))['total'] or 0
    due_amount = invoices.aggregate(total=Sum('due_amount'))['total'] or 0

    paid_invoices = invoices.filter(payment_status='Paid').count()
    unpaid_invoices = invoices.filter(payment_status='Unpaid').count()
    partial_invoices = invoices.filter(payment_status='Partial').count()

    low_stock_products = 0
    for product in products.filter(status=True):
        if product.stock <= product.minimum_stock:
            low_stock_products += 1

    context = {
        'branch': branch,
        'branches': Branch.objects.filter(is_active=True),
        'user_role': get_user_role(request.user),

        'total_sales': total_sales,
        'today_sales': today_sales,
        'total_paid': total_paid,
        'due_amount': due_amount,

        'total_products': total_products,
        'total_customers': total_customers,
        'total_invoices': total_invoices,

        'paid_invoices': paid_invoices,
        'unpaid_invoices': unpaid_invoices,
        'partial_invoices': partial_invoices,
        'low_stock_products': low_stock_products,

        'recent_invoices': invoices.order_by('-id')[:5],
        'recent_payments': payments.order_by('-id')[:5],
    }

    return render(request, 'dashboard/dashboard.html', context)


@login_required
def switch_branch(request):
    if not request.user.is_superuser:
        messages.error(request, "Only Super Admin can switch branch.")
        return redirect('dashboard')

    branch_id = request.POST.get('branch_id')

    if branch_id == "all":
        request.session['selected_branch_id'] = None
        messages.success(request, "Showing all branches data.")
    else:
        request.session['selected_branch_id'] = branch_id
        messages.success(request, "Branch switched successfully.")

    return redirect('dashboard')


@login_required
def company_settings(request):
    setting = CompanySetting.objects.first()

    if request.method == "POST":
        if setting is None:
            setting = CompanySetting()

        setting.company_name = request.POST.get('company_name')
        setting.phone = request.POST.get('phone')
        setting.email = request.POST.get('email')
        setting.gst_number = request.POST.get('gst_number')
        setting.address = request.POST.get('address')
        setting.invoice_prefix = request.POST.get('invoice_prefix')
        setting.terms_conditions = request.POST.get('terms_conditions')

        if request.FILES.get('logo'):
            setting.logo = request.FILES.get('logo')

        setting.save()

        messages.success(request, "Company settings saved successfully")
        return redirect('company_settings')

    return render(request, 'dashboard/company_settings.html', {
        'setting': setting
    })