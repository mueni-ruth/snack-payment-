import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'snack_payment_system.settings')
django.setup()

from snack_payment.models import Snack

# Create sample snacks
snacks_data = [
    {'name': 'Mandazi', 'price': 20.00},
    {'name': 'Cakes', 'price': 50.00},
    {'name': 'Kahawa', 'price': 30.00},
    {'name': 'Smokie', 'price': 40.00},
    {'name': 'Nduma', 'price': 80.00},
    {'name': 'Eggs', 'price': 25.00},
]

for snack_data in snacks_data:
    Snack.objects.create(**snack_data)

print("Sample snacks created!")

