from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .forms import TransactionForm, CategoryForm, RegisterForm
from .models import Transaction, Category
from django.shortcuts import get_object_or_404
from django.shortcuts import render, redirect, get_object_or_404



def register_view(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('dashboard')
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    income = Transaction.objects.filter(user=request.user, category__type='income').aggregate(total=Sum('amount')).get('total') or 0
    expense = Transaction.objects.filter(user=request.user, category__type='expense').aggregate(total=Sum('amount')).get('total') or 0
    balance = income - expense

    transactions = Transaction.objects.filter(user=request.user).order_by('-date')[:5]
    return render(request, 'dashboard.html', {
        'income': income,
        'expense': expense,
        'balance': balance, 
        'transactions': transactions
    })


@login_required
def add_transaction(request):
    form = TransactionForm(request.POST or None, user=request.user)
    if form.is_valid():
        transaction = form.save(commit=False)
        transaction.user = request.user
        transaction.save()
        return redirect('dashboard')
    return render(request, 'add_transaction.html', {'form': form})


@login_required
def manage_category(request):
    form = CategoryForm(request.POST or None)
    if form.is_valid():
        category = form.save(commit=False)
        category.user = request.user
        category.save()
        return redirect('dashboard')
    return render(request, 'category.html', {'form': form})


@login_required
def category_list(request):
    categories = Category.objects.filter(user=request.user)
    return render(request, 'category_list.html', {'categories': categories})


@login_required
def edit_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction, user=request.user)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = TransactionForm(instance=transaction, user=request.user)
    return render(request, 'edit_transaction.html', {'form': form})


@login_required
def delete_transaction(request, pk):
   transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
   transaction.delete()
   return redirect('dashboard')
