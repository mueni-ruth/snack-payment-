from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Sum, Count
from .models import User, Snack, Payment
from .forms import UserRegistrationForm, SnackForm, PaymentForm
from mpesa.stk_push import MpesaSTKPush

def admin_required(function=None):
    actual_decorator = user_passes_test(
        lambda u: u.is_authenticated and u.role == 'admin',
        login_url='/login/'
    )
    if function:
        return actual_decorator(function)
    return actual_decorator

def customer_required(function=None):
    actual_decorator = user_passes_test(
        lambda u: u.is_authenticated and u.role == 'customer',
        login_url='/login/'
    )
    if function:
        return actual_decorator(function)
    return actual_decorator

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created successfully! Please log in.')
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'auth/register.html', {'form': form})

@login_required
def dashboard(request):
    if request.user.role == 'admin':
        return admin_dashboard(request)
    else:
        return customer_dashboard(request)

@admin_required
def admin_dashboard(request):
    # Dashboard statistics
    total_customers = User.objects.filter(role='customer').count()
    total_snacks = Snack.objects.count()
    total_revenue = Payment.objects.filter(status='successful').aggregate(Sum('amount'))['amount__sum'] or 0
    recent_transactions = Payment.objects.select_related('user', 'snack').order_by('-created_at')[:10]
    
    context = {
        'total_customers': total_customers,
        'total_snacks': total_snacks,
        'total_revenue': total_revenue,
        'recent_transactions': recent_transactions,
    }
    return render(request, 'admin/dashboard.html', context)

@customer_required
def customer_dashboard(request):
    snacks = Snack.objects.filter(is_available=True)
    recent_payments = Payment.objects.filter(user=request.user).select_related('snack').order_by('-created_at')[:5]
    
    context = {
        'snacks': snacks,
        'recent_payments': recent_payments,
    }
    return render(request, 'customer/dashboard.html', context)

@customer_required
def initiate_payment(request):
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.user = request.user
            
            # Create payment record with pending status
            payment.status = 'pending'
            payment.save()
            
            # Initiate STK Push
            mpesa = MpesaSTKPush()
            result = mpesa.initiate_stk_push(
                phone=payment.phone,
                amount=payment.amount,
                account_reference=f"SNACK{payment.id}",
                transaction_desc=f"Payment for {payment.snack.name}"
            )
            
            if result.get('success'):
                # Store checkout request ID temporarily
                payment.mpesa_receipt = result.get('checkout_request_id')
                payment.save()
                
                messages.success(request, 'Payment request sent! Check your phone to complete the payment.')
                return redirect('payment_history')
            else:
                payment.status = 'failed'
                payment.save()
                messages.error(request, f"Payment failed: {result.get('error')}")
    else:
        form = PaymentForm()
    
    return render(request, 'customer/pay.html', {'form': form})

@customer_required
def payment_history(request):
    payments = Payment.objects.filter(user=request.user).select_related('snack').order_by('-created_at')
    return render(request, 'customer/history.html', {'payments': payments})

@admin_required
def manage_snacks(request):
    snacks = Snack.objects.all()
    
    if request.method == 'POST':
        form = SnackForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Snack added successfully!')
            return redirect('manage_snacks')
    else:
        form = SnackForm()
    
    context = {
        'snacks': snacks,
        'form': form,
    }
    return render(request, 'admin/snacks.html', context)

@admin_required
def edit_snack(request, snack_id):
    snack = get_object_or_404(Snack, id=snack_id)
    
    if request.method == 'POST':
        form = SnackForm(request.POST, instance=snack)
        if form.is_valid():
            form.save()
            messages.success(request, 'Snack updated successfully!')
            return redirect('manage_snacks')
    else:
        form = SnackForm(instance=snack)
    
    return render(request, 'admin/edit_snack.html', {'form': form, 'snack': snack})

@admin_required
def delete_snack(request, snack_id):
    snack = get_object_or_404(Snack, id=snack_id)
    snack.delete()
    messages.success(request, 'Snack deleted successfully!')
    return redirect('manage_snacks')

@admin_required
def view_transactions(request):
    transactions = Payment.objects.select_related('user', 'snack').all()
    
    # Filtering
    status_filter = request.GET.get('status')
    if status_filter:
        transactions = transactions.filter(status=status_filter)
    
    context = {
        'transactions': transactions,
        'status_choices': Payment.STATUS_CHOICES,
    }
    return render(request, 'admin/transactions.html', context)