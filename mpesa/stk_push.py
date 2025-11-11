import requests
import base64
from datetime import datetime
from django.conf import settings
import json

class MpesaSTKPush:
    def __init__(self):
        self.consumer_key = settings.ZWvpE2hw6aXnuQAzrUvu3z7HIeXn2B0gasjfH0OrUAQegsPY
        self.consumer_secret = settings.QaPfHhyjfvy7gGybDllARGTGs6tHHN6frUhtF5J9Ak8wQtva7aKHdAKC8TIvLpBz
        self.shortcode = settings.MPESA_SHORTCODE
        self.passkey = settings .bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919
        self.callback_url = settings.MPESA_CALLBACK_URL
        self.access_token = None
        
    def get_access_token(self):
        """Get M-Pesa access token"""
        url = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
        
        try:
            response = requests.get(
                url,
                auth=(self.consumer_key, self.consumer_secret),
                timeout=30
            )
            response.raise_for_status()
            self.access_token = response.json()['access_token']
            return self.access_token
        except requests.exceptions.RequestException as e:
            print(f"Error getting access token: {e}")
            return None
    
    def generate_password(self):
        """Generate Lipa Na M-Pesa Online Password"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        data = f"{self.shortcode}{self.passkey}{timestamp}"
        encoded = base64.b64encode(data.encode()).decode()
        return encoded, timestamp
    
    def initiate_stk_push(self, phone, amount, account_reference, transaction_desc):
        """Initiate STK Push to customer's phone"""
        if not self.access_token:
            self.get_access_token()
            
        if not self.access_token:
            return {"error": "Could not get access token"}
        
        password, timestamp = self.generate_password()
        
        # Format phone number (ensure it starts with 254)
        if phone.startswith('0'):
            phone = '254' + phone[1:]
        elif phone.startswith('+254'):
            phone = phone[1:]
        elif phone.startswith('254'):
            phone = phone
        else:
            return {"error": "Invalid phone number format"}
        
        payload = {
            "BusinessShortCode": self.shortcode,
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": int(amount),
            "PartyA": phone,
            "PartyB": self.shortcode,
            "PhoneNumber": phone,
            "CallBackURL": self.callback_url,
            "AccountReference": account_reference,
            "TransactionDesc": transaction_desc
        }
        
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.post(
                "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest",
                json=payload,
                headers=headers,
                timeout=30
            )
            
            response_data = response.json()
            
            if response.status_code == 200:
                if response_data.get('ResponseCode') == '0':
                    return {
                        "success": True,
                        "checkout_request_id": response_data['CheckoutRequestID'],
                        "response_code": response_data['ResponseCode'],
                        "customer_message": response_data['CustomerMessage']
                    }
                else:
                    return {
                        "success": False,
                        "error": response_data.get('CustomerMessage', 'Payment request failed'),
                        "response_code": response_data.get('ResponseCode')
                    }
            else:
                return {
                    "success": False,
                    "error": f"HTTP {response.status_code}: {response_data.get('errorMessage', 'Unknown error')}"
                }
                
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": f"Network error: {str(e)}"
            }