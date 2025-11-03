from django.contrib import admin
from .models import Expense, Category, Budget

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'created_at']
    list_filter = ['user', 'created_at']
    search_fields = ['name', 'user__username']

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ['description', 'amount', 'category', 'user', 'date', 'is_recurring']
    list_filter = ['category', 'user', 'date', 'is_recurring']
    search_fields = ['description', 'user__username']
    date_hierarchy = 'date'

@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ['user', 'amount', 'month', 'year', 'category']
    list_filter = ['user', 'month', 'year']
    search_fields = ['user__username']