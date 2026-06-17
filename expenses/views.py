from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import (
    Expense,
    ExpenseCategory
)


@login_required
def expense_list(request):

    expenses = Expense.objects.all().order_by('-id')

    return render(
        request,
        'expenses/expense_list.html',
        {
            'expenses': expenses
        }
    )


@login_required
def expense_add(request):

    categories = ExpenseCategory.objects.all()

    if request.method == "POST":

        Expense.objects.create(
            category_id=request.POST.get('category'),
            title=request.POST.get('title'),
            amount=request.POST.get('amount'),
            payment_method=request.POST.get('payment_method'),
            expense_date=request.POST.get('expense_date'),
            notes=request.POST.get('notes')
        )

        messages.success(
            request,
            "Expense Added Successfully"
        )

        return redirect('expense_list')

    return render(
        request,
        'expenses/expense_form.html',
        {
            'categories': categories
        }
    )


@login_required
def expense_edit(request, id):

    expense = get_object_or_404(
        Expense,
        id=id
    )

    categories = ExpenseCategory.objects.all()

    if request.method == "POST":

        expense.category_id = request.POST.get('category')
        expense.title = request.POST.get('title')
        expense.amount = request.POST.get('amount')
        expense.payment_method = request.POST.get('payment_method')
        expense.expense_date = request.POST.get('expense_date')
        expense.notes = request.POST.get('notes')

        expense.save()

        messages.success(
            request,
            "Expense Updated Successfully"
        )

        return redirect('expense_list')

    return render(
        request,
        'expenses/expense_form.html',
        {
            'expense': expense,
            'categories': categories
        }
    )


@login_required
def expense_delete(request, id):

    expense = get_object_or_404(
        Expense,
        id=id
    )

    expense.delete()

    messages.success(
        request,
        "Expense Deleted Successfully"
    )

    return redirect('expense_list')