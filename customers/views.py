from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Customer
from accounts.utils import get_user_branch


@login_required
def customer_list(request):
    query = request.GET.get('q')
    branch = get_user_branch(request.user)

    if request.user.is_superuser:
        customers = Customer.objects.all().order_by('-id')
    else:
        customers = Customer.objects.filter(branch=branch).order_by('-id')

    if query:
        customers = (
            customers.filter(name__icontains=query) |
            customers.filter(phone__icontains=query) |
            customers.filter(email__icontains=query) |
            customers.filter(gst_number__icontains=query)
        )

    return render(request, 'customers/customer_list.html', {
        'customers': customers,
        'query': query,
    })


@login_required
def customer_add(request):
    branch = get_user_branch(request.user)

    if request.method == "POST":
        Customer.objects.create(
            branch=branch,
            name=request.POST.get('name'),
            phone=request.POST.get('phone'),
            email=request.POST.get('email'),
            gst_number=request.POST.get('gst_number'),
            address=request.POST.get('address'),
            city=request.POST.get('city'),
            state=request.POST.get('state'),
        )

        messages.success(request, "Customer added successfully")
        return redirect('customer_list')

    return render(request, 'customers/customer_form.html')


@login_required
def customer_edit(request, id):
    branch = get_user_branch(request.user)

    if request.user.is_superuser:
        customer = get_object_or_404(Customer, id=id)
    else:
        customer = get_object_or_404(Customer, id=id, branch=branch)

    if request.method == "POST":
        customer.name = request.POST.get('name')
        customer.phone = request.POST.get('phone')
        customer.email = request.POST.get('email')
        customer.gst_number = request.POST.get('gst_number')
        customer.address = request.POST.get('address')
        customer.city = request.POST.get('city')
        customer.state = request.POST.get('state')
        customer.status = True if request.POST.get('status') == 'on' else False
        customer.save()

        messages.success(request, "Customer updated successfully")
        return redirect('customer_list')

    return render(request, 'customers/customer_form.html', {
        'customer': customer
    })


@login_required
def customer_delete(request, id):
    branch = get_user_branch(request.user)

    if request.user.is_superuser:
        customer = get_object_or_404(Customer, id=id)
    else:
        customer = get_object_or_404(Customer, id=id, branch=branch)

    customer.delete()
    messages.success(request, "Customer deleted successfully")
    return redirect('customer_list')