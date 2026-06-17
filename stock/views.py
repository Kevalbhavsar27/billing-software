from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from products.models import Product
from .models import StockHistory


@login_required
def stock_history(request):
    query = request.GET.get('q')

    histories = StockHistory.objects.all().order_by('-id')

    if query:
        histories = (
            histories.filter(product__name__icontains=query) |
            histories.filter(product__sku__icontains=query) |
            histories.filter(stock_type__icontains=query)
        )

    return render(request, 'stock/stock_history.html', {
        'histories': histories,
        'query': query,
    })


@login_required
def stock_in(request):
    products = Product.objects.filter(status=True).order_by('name')

    if request.method == "POST":
        product_id = request.POST.get('product')
        quantity = int(request.POST.get('quantity') or 0)
        note = request.POST.get('note')

        product = get_object_or_404(Product, id=product_id)

        if quantity <= 0:
            messages.error(request, "Quantity must be greater than 0")
            return redirect('stock_in')

        previous_stock = product.stock
        product.stock += quantity
        product.save()

        StockHistory.objects.create(
            product=product,
            stock_type='IN',
            quantity=quantity,
            previous_stock=previous_stock,
            current_stock=product.stock,
            note=note
        )

        messages.success(request, "Stock added successfully")
        return redirect('stock_history')

    return render(request, 'stock/stock_form.html', {
        'products': products,
        'stock_type': 'IN',
        'title': 'Stock In',
    })


@login_required
def stock_out(request):
    products = Product.objects.filter(status=True).order_by('name')

    if request.method == "POST":
        product_id = request.POST.get('product')
        quantity = int(request.POST.get('quantity') or 0)
        note = request.POST.get('note')

        product = get_object_or_404(Product, id=product_id)

        if quantity <= 0:
            messages.error(request, "Quantity must be greater than 0")
            return redirect('stock_out')

        if product.stock < quantity:
            messages.error(request, f"Not enough stock. Available: {product.stock}")
            return redirect('stock_out')

        previous_stock = product.stock
        product.stock -= quantity
        product.save()

        StockHistory.objects.create(
            product=product,
            stock_type='OUT',
            quantity=quantity,
            previous_stock=previous_stock,
            current_stock=product.stock,
            note=note
        )

        messages.success(request, "Stock removed successfully")
        return redirect('stock_history')

    return render(request, 'stock/stock_form.html', {
        'products': products,
        'stock_type': 'OUT',
        'title': 'Stock Out',
    })


@login_required
def low_stock(request):
    products = Product.objects.filter(status=True).order_by('stock')

    low_products = []

    for product in products:
        if product.stock <= product.minimum_stock:
            low_products.append(product)

    return render(request, 'stock/low_stock.html', {
        'products': low_products,
    })