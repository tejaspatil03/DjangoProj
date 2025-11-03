from django.urls import path
from . import views

urls= [
    path('', views.login_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    
    # API endpoints
    path('api/expenses/', views.get_expenses, name='get_expenses'),
    path('api/expenses/add/', views.add_expense, name='add_expense'),
    path('api/expenses/update/<int:expense_id>/', views.update_expense, name='update_expense'),
    path('api/expenses/delete/<int:expense_id>/', views.delete_expense, name='delete_expense'),
    path('api/categories/', views.get_categories, name='get_categories'),
    path('api/analytics/', views.get_analytics, name='get_analytics'),
    path('api/budget/set/', views.set_budget, name='set_budget'),
]