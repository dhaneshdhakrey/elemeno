import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.db import connection

def fix_sequences():
    with connection.cursor() as cursor:
        print("Resetting customer sequence...")
        cursor.execute("SELECT setval(pg_get_serial_sequence('customers', 'customer_id'), coalesce(max(customer_id), 1), max(customer_id) IS NOT null) FROM customers;")
        
        print("Resetting loan sequence...")
        cursor.execute("SELECT setval(pg_get_serial_sequence('loans', 'loan_id'), coalesce(max(loan_id), 1), max(loan_id) IS NOT null) FROM loans;")
        
    print("Done.")

if __name__ == "__main__":
    fix_sequences()
