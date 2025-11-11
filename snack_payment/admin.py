from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Snack, Payment

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'phone', 'role', 'is_active']
    list_filter = ['role', 'is_active']
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('phone', 'role')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional Info', {'fields': ('phone', 'role')}),
    )

@admin.register(Snack)
class SnackAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'is_available', 'created_at']
    list_filter = ['is_available']
    search_fields = ['name']
    list_editable = ['price', 'is_available']

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'snack', 'quantity', 'amount', 'status', 'transaction_date']
    list_filter = ['status', 'transaction_date']
    search_fields = ['user__username', 'snack__name', 'mpesa_receipt']
    readonly_fields = ['transaction_date', 'created_at']