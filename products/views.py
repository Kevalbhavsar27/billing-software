from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Product
from accounts.utils import get_user_branch
from accounts.permissions import role_required

@login_required
def product_list(request):
    query = request.GET.get('q')
    branch = get_user_branch(request.user)

    if request.user.is_superuser:
        products = Product.objects.all().order_by('-id')
    else:
        products = Product.objects.filter(branch=branch).order_by('-id')

    if query:
        products = products.filter(name__icontains=query) | products.filter(sku__icontains=query)

    return render(request, 'products/product_list.html', {
        'products': products,
        'query': query,
    })


@login_required
@role_required(['Admin', 'Manager'])
def product_add(request):
    branch = get_user_branch(request.user)

    if request.method == "POST":
        sku = request.POST.get('sku')

        if request.user.is_superuser:
            exists = Product.objects.filter(sku=sku).exists()
        else:
            exists = Product.objects.filter(branch=branch, sku=sku).exists()

        if exists:
            messages.error(request, "SKU already exists in this branch")
            return redirect('product_add')

        Product.objects.create(
            branch=branch,
            name=request.POST.get('name'),
            sku=sku,
            barcode=request.POST.get('barcode'),
            category=request.POST.get('category'),
            price=request.POST.get('price'),
            purchase_price=request.POST.get('purchase_price') or 0,
            gst_percentage=request.POST.get('gst_percentage') or 0,
            stock=request.POST.get('stock') or 0,
            minimum_stock=request.POST.get('minimum_stock') or 5,
            description=request.POST.get('description'),
        )

        messages.success(request, "Product added successfully")
        return redirect('product_list')

    return render(request, 'products/product_form.html')


@login_required
@role_required(['Admin'])

def product_edit(request, id):
    branch = get_user_branch(request.user)

    if request.user.is_superuser:
        product = get_object_or_404(Product, id=id)
    else:
        product = get_object_or_404(Product, id=id, branch=branch)

    if request.method == "POST":
        sku = request.POST.get('sku')

        if request.user.is_superuser:
            exists = Product.objects.filter(sku=sku).exclude(id=product.id).exists()
        else:
            exists = Product.objects.filter(branch=branch, sku=sku).exclude(id=product.id).exists()

        if exists:
            messages.error(request, "SKU already exists in this branch")
            return redirect('product_edit', id=product.id)

        product.name = request.POST.get('name')
        product.sku = sku
        product.barcode = request.POST.get('barcode')
        product.category = request.POST.get('category')
        product.price = request.POST.get('price')
        product.purchase_price = request.POST.get('purchase_price') or 0
        product.gst_percentage = request.POST.get('gst_percentage') or 0
        product.stock = request.POST.get('stock') or 0
        product.minimum_stock = request.POST.get('minimum_stock') or 5
        product.description = request.POST.get('description')
        product.status = True if request.POST.get('status') == 'on' else False
        product.save()

        messages.success(request, "Product updated successfully")
        return redirect('product_list')

    return render(request, 'products/product_form.html', {
        'product': product
    })


@login_required
@role_required(['Admin'])

def product_delete(request, id):
    branch = get_user_branch(request.user)

    if request.user.is_superuser:
        product = get_object_or_404(Product, id=id)
    else:
        product = get_object_or_404(Product, id=id, branch=branch)

    product.delete()
    messages.success(request, "Product deleted successfully")
    return redirect('product_list')