from django.shortcuts import render
from django.http import JsonResponse

# Create your views here.

import json
from django.db import transaction
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from error import HttpError
from .models import Customer

@csrf_exempt
@require_http_methods(["POST"])
def register(request):
    try:
        data = json.loads(request.body)
        
        # Extract fields
        first_name = data.get('first_name')
        last_name = data.get('last_name')
        age = data.get('age')
        monthly_income = data.get('monthly_income')
        phone_number = data.get('phone_number')
        
        # Validation
        if not all([first_name, last_name, age, monthly_income, phone_number]):
            return HttpError.bad_request("Missing required fields")
            
        # Logically, monthly_income should be int/float
        monthly_income = int(monthly_income)
        
        # Calculate approved limit
        # 36 * monthly_salary, rounded to nearest lakh
        # Example: 36 * 10000 = 360000 -> 400000? Or just nearest?
        # Round to nearest 100,000. 
        # Python round(x, -5) rounds to nearest 100,000
        
        calculated_limit = 36 * monthly_income
        approved_limit = round(calculated_limit, -5) # Rounds to nearest 100,000
        
        # Create Customer
        customer = Customer.objects.create(
            first_name=first_name,
            last_name=last_name,
            age=age,
            monthly_salary=monthly_income,
            approved_limit=approved_limit,
            phone_number=phone_number,
            current_debt=0
        )
        
        response_data = {
            "customer_id": customer.customer_id,
            "name": f"{first_name} {last_name}",
            "age": customer.age,
            "monthly_income": int(customer.monthly_salary),
            "approved_limit": int(customer.approved_limit),
            "phone_number": int(customer.phone_number)
        }
        
        return JsonResponse(response_data)
        
    except ValueError:
        return HttpError.bad_request("Invalid data format")
    except Exception as e:
        return HttpError.internal_server_error(str(e))

    except Exception as e:
        return HttpError.internal_server_error(str(e))

@csrf_exempt
@require_http_methods(["POST"])
def check_eligibility(request):
    try:
        data = json.loads(request.body)
        
        customer_id = data.get('customer_id')
        loan_amount = data.get('loan_amount')
        interest_rate = data.get('interest_rate')
        tenure = data.get('tenure')
        
        if not all([customer_id, loan_amount, interest_rate, tenure]):
            return HttpError.bad_request("Missing required fields")
            
        from .logic import check_loan_eligibility
        result = check_loan_eligibility(
            customer_id=customer_id, 
            loan_amount=float(loan_amount), 
            interest_rate=float(interest_rate), 
            tenure=int(tenure)
        )
        
        if result is None:
             return HttpError.not_found("Customer not found")
             
        return JsonResponse(result)
        
    except ValueError:
        return HttpError.bad_request("Invalid data format")
    except Exception as e:
        return HttpError.internal_server_error(str(e))

@csrf_exempt
@require_http_methods(["POST"])
def create_loan(request):
    try:
        data = json.loads(request.body)
        
        customer_id = data.get('customer_id')
        loan_amount = data.get('loan_amount')
        interest_rate = data.get('interest_rate')
        tenure = data.get('tenure')
        
        if not all([customer_id, loan_amount, interest_rate, tenure]):
            return HttpError.bad_request("Missing required fields")
            
        from .logic import check_loan_eligibility
        eligibility = check_loan_eligibility(
            customer_id=customer_id, 
            loan_amount=float(loan_amount), 
            interest_rate=float(interest_rate), 
            tenure=int(tenure)
        )
        
        if eligibility is None:
             return HttpError.not_found("Customer not found")
        
        response = {
            "loan_id": None,
            "customer_id": int(customer_id),
            "loan_approved": False,
            "message": "Loan rejected based on eligibility criteria",
            "monthly_installment": 0
        }

        if eligibility['approval']:
            # Create Loan
            from .models import Loan, Customer
            from datetime import date
            from dateutil.relativedelta import relativedelta
            
            customer = Customer.objects.get(customer_id=customer_id)
            start_date = date.today()
            end_date = start_date + relativedelta(months=int(tenure))
            
            loan = Loan.objects.create(
                customer=customer,
                loan_amount=float(loan_amount),
                tenure=int(tenure),
                interest_rate=eligibility['corrected_interest_rate'],
                monthly_repayment=eligibility['monthly_installment'],
                emis_paid_on_time=0,
                start_date=start_date,
                end_date=end_date
            )
            
            response["loan_id"] = loan.loan_id
            response["loan_approved"] = True
            response["message"] = "Loan approved"
            response["monthly_installment"] = eligibility['monthly_installment']
            
        return JsonResponse(response)

    except ValueError:
        return HttpError.bad_request("Invalid data format")
    except Exception as e:
        return HttpError.internal_server_error(str(e))

@csrf_exempt
@require_http_methods(["GET"])
def view_loan(request, loan_id):
    try:
        from .models import Loan
        loan = Loan.objects.select_related('customer').get(loan_id=loan_id)
        customer = loan.customer
        
        response = {
            "loan_id": loan.loan_id,
            "customer": {
                "id": customer.customer_id,
                "first_name": customer.first_name,
                "last_name": customer.last_name,
                "phone_number": int(customer.phone_number), # Cast to int per schema, though stored as char in DB
                "age": customer.age
            },
            "loan_amount": float(loan.loan_amount),
            "interest_rate": float(loan.interest_rate),
            "monthly_installment": float(loan.monthly_repayment),
            "tenure": loan.tenure
        }
        return JsonResponse(response)
        
    except Loan.DoesNotExist:
        return HttpError.not_found("Loan not found")
    except Exception as e:
        return HttpError.internal_server_error(str(e))

@csrf_exempt
@require_http_methods(["GET"])
def view_loans_by_customer(request, customer_id):
    try:
        from .models import Loan, Customer
        
        # Check if customer exists
        if not Customer.objects.filter(customer_id=customer_id).exists():
           return HttpError.not_found("Customer not found")

        loans = Loan.objects.filter(customer_id=customer_id)
        
        if not loans.exists():
            return HttpError.not_found("No loan found")
        
        response_list = []
        for loan in loans:
            repayments_left = loan.tenure - loan.emis_paid_on_time
            item = {
                "loan_id": loan.loan_id,
                "loan_amount": float(loan.loan_amount),
                "interest_rate": float(loan.interest_rate),
                "monthly_installment": float(loan.monthly_repayment),
                "repayments_left": repayments_left
            }
            response_list.append(item)
            
        return JsonResponse(response_list, safe=False)
        
    except Exception as e:
        return HttpError.internal_server_error(str(e))

def health_check(request):
    """
    Health check endpoint to verify the application is running.
    """
    return JsonResponse({"status": "ok"})
