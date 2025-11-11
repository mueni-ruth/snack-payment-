from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from snack_payment import views as snack_views
from mpesa.callback import handle_mpesa_callback

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', snack_views.dashboard, name='dashboard'),
    path('register/', snack_views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='auth/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page="login"), name='logout'),
    
    # Customer routes
    path('pay/', snack_views.initiate_payment, name='initiate_payment'),
    path('history/', snack_views.payment_history, name='payment_history'),
    
    # Admin routes
    path('admin/snacks/', snack_views.manage_snacks, name='manage_snacks'),
    path('admin/snacks/edit/<int:snack_id>/', snack_views.edit_snack, name='edit_snack'),
    path('admin/snacks/delete/<int:snack_id>/', snack_views.delete_snack, name='delete_snack'),
    path('admin/transactions/', snack_views.view_transactions, name='view_transactions'),
    
    # M-Pesa callback
    path('mpesa/callback/', handle_mpesa_callback, name='mpesa_callback'),
]