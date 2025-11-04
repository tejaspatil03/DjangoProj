from django.shortcuts import render, redirect
from django.http import JsonResponse
import json
from datetime import datetime
from bson import ObjectId
from .db import expenses_collection, categories_collection, budgets_collection, users_collection
import hashlib

# Debug: Print to verify collections are loaded
print("Collections imported:", users_collection, expenses_collection)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed):
    return hash_password(password) == hashed

def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        print(f"Registration attempt: username={username}, email={email}")
        
        if users_collection.find_one({'username': username}):
            print(f"Username {username} already exists")
            return JsonResponse({'success': False, 'message': 'Username already exists'})
        
        user = {
            'username': username,
            'email': email,
            'password': hash_password(password),
            'created_at': datetime.now()
        }
        
        try:
            user_id = users_collection.insert_one(user).inserted_id
            print(f"✓ User created successfully with ID: {user_id}")
            
            request.session['user_id'] = str(user_id)
            request.session['username'] = username
            
            return JsonResponse({'success': True, 'redirect': '/dashboard/'})
        except Exception as e:
            print(f"✗ Error creating user: {e}")
            return JsonResponse({'success': False, 'message': 'Registration failed'})
    
    return render(request, 'register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = users_collection.find_one({'username': username})
        
        if user and verify_password(password, user['password']):
            request.session['user_id'] = str(user['_id'])
            request.session['username'] = username
            return JsonResponse({'success': True, 'redirect': '/dashboard/'})
        else:
            return JsonResponse({'success': False, 'message': 'Invalid credentials'})
    
    return render(request, 'login.html')

def logout_view(request):
    request.session.flush()
    return redirect('login')

def dashboard_view(request):
    if 'user_id' not in request.session:
        return redirect('login')
    return render(request, 'dashboard.html', {'username': request.session.get('username')})

def get_expenses(request):
    if 'user_id' not in request.session:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    
    user_id = request.session['user_id']
    expenses = list(expenses_collection.find({'user_id': user_id}))
    
    for expense in expenses:
        expense['_id'] = str(expense['_id'])
        expense['date'] = expense['date'].strftime('%Y-%m-%d') if isinstance(expense['date'], datetime) else expense['date']
    
    return JsonResponse({'expenses': expenses})

def add_expense(request):
    if 'user_id' not in request.session:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    
    if request.method == 'POST':
        user_id = request.session['user_id']
        data = json.loads(request.body)
        category_name = data.get('category')
        
        category = categories_collection.find_one({
            'user_id': user_id,
            'name': category_name
        })
        
        if not category:
            category = {
                'user_id': user_id,
                'name': category_name,
                'created_at': datetime.now()
            }
            category_id = categories_collection.insert_one(category).inserted_id
        else:
            category_id = category['_id']
        
        expense = {
            'user_id': user_id,
            'category_id': str(category_id),
            'category_name': category_name,
            'amount': float(data.get('amount')),
            'description': data.get('description'),
            'date': datetime.strptime(data.get('date'), '%Y-%m-%d'),
            'is_recurring': data.get('is_recurring', False),
            'created_at': datetime.now(),
            'updated_at': datetime.now()
        }
        
        expense_id = expenses_collection.insert_one(expense).inserted_id
        
        return JsonResponse({
            'success': True,
            'expense': {
                'id': str(expense_id),
                'amount': expense['amount'],
                'description': expense['description'],
                'date': data.get('date'),
                'category': category_name,
                'is_recurring': expense['is_recurring']
            }
        })

def update_expense(request, expense_id):
    if 'user_id' not in request.session:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    
    if request.method == 'PUT':
        user_id = request.session['user_id']
        data = json.loads(request.body)
        category_name = data.get('category')
        
        category = categories_collection.find_one({
            'user_id': user_id,
            'name': category_name
        })
        
        if not category:
            category = {
                'user_id': user_id,
                'name': category_name,
                'created_at': datetime.now()
            }
            category_id = categories_collection.insert_one(category).inserted_id
        else:
            category_id = category['_id']
        
        expenses_collection.update_one(
            {'_id': ObjectId(expense_id), 'user_id': user_id},
            {'$set': {
                'category_id': str(category_id),
                'category_name': category_name,
                'amount': float(data.get('amount')),
                'description': data.get('description'),
                'date': datetime.strptime(data.get('date'), '%Y-%m-%d'),
                'is_recurring': data.get('is_recurring', False),
                'updated_at': datetime.now()
            }}
        )
        
        return JsonResponse({'success': True})

def delete_expense(request, expense_id):
    if 'user_id' not in request.session:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    
    if request.method == 'DELETE':
        user_id = request.session['user_id']
        expenses_collection.delete_one({
            '_id': ObjectId(expense_id),
            'user_id': user_id
        })
        return JsonResponse({'success': True})

def get_categories(request):
    if 'user_id' not in request.session:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    
    user_id = request.session['user_id']
    categories = list(categories_collection.find({'user_id': user_id}))
    
    for category in categories:
        category['_id'] = str(category['_id'])
    
    return JsonResponse({'categories': categories})

def get_analytics(request):
    if 'user_id' not in request.session:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    
    user_id = request.session['user_id']
    month = int(request.GET.get('month', datetime.now().month))
    year = int(request.GET.get('year', datetime.now().year))
    
    expenses = list(expenses_collection.find({
        'user_id': user_id,
        'date': {
            '$gte': datetime(year, month, 1),
            '$lt': datetime(year, month + 1, 1) if month < 12 else datetime(year + 1, 1, 1)
        }
    }))
    
    category_wise = {}
    total_spent = 0
    
    for expense in expenses:
        total_spent += expense['amount']
        cat_name = expense.get('category_name', 'Uncategorized')
        if cat_name in category_wise:
            category_wise[cat_name] += expense['amount']
        else:
            category_wise[cat_name] = expense['amount']
    
    category_list = [{'category__name': k, 'total': v} for k, v in category_wise.items()]
    category_list.sort(key=lambda x: x['total'], reverse=True)
    
    budget = budgets_collection.find_one({
        'user_id': user_id,
        'month': month,
        'year': year
    })
    
    budget_amount = float(budget['amount']) if budget else 0
    
    return JsonResponse({
        'total_spent': total_spent,
        'budget': budget_amount,
        'remaining': budget_amount - total_spent,
        'category_wise': category_list
    })

def set_budget(request):
    if 'user_id' not in request.session:
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    
    if request.method == 'POST':
        user_id = request.session['user_id']
        data = json.loads(request.body)
        month = int(data.get('month'))
        year = int(data.get('year'))
        amount = float(data.get('amount'))
        
        budgets_collection.update_one(
            {
                'user_id': user_id,
                'month': month,
                'year': year
            },
            {
                '$set': {
                    'amount': amount,
                    'updated_at': datetime.now()
                },
                '$setOnInsert': {
                    'created_at': datetime.now()
                }
            },
            upsert=True
        )
        
        return JsonResponse({'success': True})