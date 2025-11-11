import json
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from django.utils import timezone
from snack_payment.models import Payment

@csrf_exempt
def handle_mpesa_callback(request):
    """Handle M-Pesa STK Push callback"""
    if request.method == 'POST':
        try:
            callback_data = json.loads(request.body)
            
            # Extract callback metadata
            stk_callback = callback_data.get('Body', {}).get('stkCallback', {})
            checkout_request_id = stk_callback.get('CheckoutRequestID')
            result_code = stk_callback.get('ResultCode')
            result_desc = stk_callback.get('ResultDesc')
            
            # Find the payment record
            try:
                payment = Payment.objects.get(mpesa_receipt=checkout_request_id)
            except Payment.DoesNotExist:
                # Try to find by checkout request ID in metadata
                payment = None
                # You might want to store checkout_request_id in a separate field
                # For this example, we'll assume it's stored in mpesa_receipt temporarily
                
            if result_code == 0:
                # Successful payment
                callback_metadata = stk_callback.get('CallbackMetadata', {}).get('Item', [])
                
                receipt_number = None
                phone = None
                amount = None
                
                for item in callback_metadata:
                    if item.get('Name') == 'MpesaReceiptNumber':
                        receipt_number = item.get('Value')
                    elif item.get('Name') == 'PhoneNumber':
                        phone = item.get('Value')
                    elif item.get('Name') == 'Amount':
                        amount = item.get('Value')
                
                if payment:
                    payment.status = 'successful'
                    payment.mpesa_receipt = receipt_number
                    payment.phone = phone or payment.phone
                    if amount:
                        payment.amount = amount
                    payment.transaction_date = timezone.now()
                    payment.save()
                    
                    print(f"Payment successful: {receipt_number}")
                
            else:
                # Failed payment
                if payment:
                    payment.status = 'failed'
                    payment.save()
                    print(f"Payment failed: {result_desc}")
            
            return HttpResponse(status=200)
            
        except json.JSONDecodeError:
            return HttpResponse(status=400)
        except Exception as e:
            print(f"Error processing callback: {e}")
            return HttpResponse(status=500)
    
    return HttpResponse(status=405)