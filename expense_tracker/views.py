from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Sum
from .models import Expense, Category, Budget
import json
from datetime import datetime
from decimal import Decimal

def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        if User.objects.filter(username=username).exists():
            return JsonResponse({'success': False, 'message': 'Username already exists'})
        
        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user)
        return JsonResponse({'success': True, 'redirect': '/dashboard/'})
    
    return render(request, 'register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return JsonResponse({'success': True, 'redirect': '/dashboard/'})
        else:
            return JsonResponse({'success': False, 'message': 'Invalid credentials'})
    
    return render(request, 'login.html')

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard_view(request):
    return render(request, 'dashboard.html')

@login_required
def get_expenses(request):
    expenses = Expense.objects.filter(user=request.user).values(
        'id', 'amount', 'description', 'date', 'category__name', 'is_recurring'
    )
    return JsonResponse({'expenses': list(expenses)})

@login_required
def add_expense(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        category_name = data.get('category')
        
        category, created = Category.objects.get_or_create(
            user=request.user,
            name=category_name
        )
        
        expense = Expense.objects.create(
            user=request.user,
            category=category,
            amount=Decimal(data.get('amount')),
            description=data.get('description'),
            date=data.get('date'),
            is_recurring=data.get('is_recurring', False)
        )
        
        return JsonResponse({
            'success': True,
            'expense': {
                'id': expense.id,
                'amount': str(expense.amount),
                'description': expense.description,
                'date': expense.date.strftime('%Y-%m-%d'),
                'category': category.name,
                'is_recurring': expense.is_recurring
            }
        })

@login_required
def update_expense(request, expense_id):
    if request.method == 'PUT':
        data = json.loads(request.body)
        expense = Expense.objects.get(id=expense_id, user=request.user)
        
        category_name = data.get('category')
        category, created = Category.objects.get_or_create(
            user=request.user,
            name=category_name
        )
        
        expense.category = category
        expense.amount = Decimal(data.get('amount'))
        expense.description = data.get('description')
        expense.date = data.get('date')
        expense.is_recurring = data.get('is_recurring', False)
        expense.save()
        
        return JsonResponse({'success': True})

@login_required
def delete_expense(request, expense_id):
    if request.method == 'DELETE':
        expense = Expense.objects.get(id=expense_id, user=request.user)
        expense.delete()
        return JsonResponse({'success': True})

@login_required
def get_categories(request):
    categories = Category.objects.filter(user=request.user).values('id', 'name')
    return JsonResponse({'categories': list(categories)})

@login_required
def get_analytics(request):
    month = request.GET.get('month', datetime.now().month)
    year = request.GET.get('year', datetime.now().year)
    
    expenses = Expense.objects.filter(
        user=request.user,
        date__month=month,
        date__year=year
    )
    
    category_wise = expenses.values('category__name').annotate(
        total=Sum('amount')
    ).order_by('-total')
    
    total_spent = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
    
    budget = Budget.objects.filter(
        user=request.user,
        month=month,
        year=year
    ).first()
    
    budget_amount = float(budget.amount) if budget else 0
    
    return JsonResponse({
        'total_spent': float(total_spent),
        'budget': budget_amount,
        'remaining': budget_amount - float(total_spent),
        'category_wise': list(category_wise)
    })

@login_required
def set_budget(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        month = data.get('month')
        year = data.get('year')
        amount = Decimal(data.get('amount'))
        
        budget, created = Budget.objects.update_or_create(
            user=request.user,
            month=month,
            year=year,
            defaults={'amount': amount}
        )
        
        return JsonResponse({'success': True})