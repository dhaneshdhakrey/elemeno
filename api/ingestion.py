import pandas as pd
import os
from django.conf import settings
from api.models import Customer, Loan
from datetime import datetime

def ingest_data():
    base_dir = settings.BASE_DIR
    customer_file = os.path.join(base_dir, 'customer_data.xlsx')
    loan_file = os.path.join(base_dir, 'loan_data.xlsx')

    if not os.path.exists(customer_file) or not os.path.exists(loan_file):
        print(f"Data files not found in {base_dir}. Skipping ingestion.")
        return

    print("-----------------------------------")
    print("Starting Data Ingestion...")
    print("-----------------------------------")

    # Ingest Customers
    try:
        print("Ingesting Customers...")
        df_customers = pd.read_excel(customer_file)
        customers_to_create = []
        for index, row in df_customers.iterrows():
            # Check if customer already exists (optional, but good for safety)
            # Since we check count==0 in apps.py, we might assume empty, but bulk_create is faster
            # However, for safety and simplicity with AutoFields, let's use standard creation or update_or_create if safer
            
            # Map fields. Ensure column names match Excel exactly
            # 'Customer ID', 'First Name', 'Last Name', 'Age', 'Phone Number', 'Monthly Salary', 'Approved Limit'
            
            customer = Customer(
                customer_id=row['Customer ID'],
                first_name=row['First Name'],
                last_name=row['Last Name'],
                age=row['Age'],
                phone_number=str(row['Phone Number']),
                monthly_salary=row['Monthly Salary'],
                approved_limit=row['Approved Limit'],
                current_debt=0  # Default
            )
            customers_to_create.append(customer)
        
        Customer.objects.bulk_create(customers_to_create, ignore_conflicts=True)
        print(f"Successfully ingested {len(customers_to_create)} customers.")

    except Exception as e:
        print(f"Error ingesting customers: {e}")

    # Ingest Loans
    try:
        print("Ingesting Loans...")
        df_loans = pd.read_excel(loan_file)
        loans_to_create = []
        
        # 'Customer ID', 'Loan ID', 'Loan Amount', 'Tenure', 'Interest Rate', 'Monthly payment', 'EMIs paid on Time', 'Date of Approval', 'End Date'
        
        for index, row in df_loans.iterrows():
            try:
                customer = Customer.objects.get(customer_id=row['Customer ID'])
                
                loan = Loan(
                    loan_id=row['Loan ID'],
                    customer=customer,
                    loan_amount=row['Loan Amount'],
                    tenure=row['Tenure'],
                    interest_rate=row['Interest Rate'],
                    monthly_repayment=row['Monthly payment'],
                    emis_paid_on_time=row['EMIs paid on Time'],
                    start_date=row['Date of Approval'],
                    end_date=row['End Date']
                )
                loans_to_create.append(loan)
            except Customer.DoesNotExist:
                print(f"Warning: Customer ID {row['Customer ID']} not found for Loan ID {row['Loan ID']}")
            except Exception as e:
                 print(f"Error processing loan row {index}: {e}")

        Loan.objects.bulk_create(loans_to_create, ignore_conflicts=True)
        print(f"Successfully ingested {len(loans_to_create)} loans.")

    except Exception as e:
        print(f"Error ingesting loans: {e}")

    print("Data Ingestion Completed.")
    
    # Reset Sequences for Postgres
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            # Customers
            cursor.execute("SELECT setval(pg_get_serial_sequence('customers', 'customer_id'), coalesce(max(customer_id), 1), max(customer_id) IS NOT null) FROM customers;")
            # Loans
            cursor.execute("SELECT setval(pg_get_serial_sequence('loans', 'loan_id'), coalesce(max(loan_id), 1), max(loan_id) IS NOT null) FROM loans;")
        print("Sequences reset successfully.")
    except Exception as e:
        print(f"Error resetting sequences: {e}")
