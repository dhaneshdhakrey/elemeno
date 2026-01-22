from .models import Customer, Loan
from datetime import date
from django.db.models import Sum

def calculate_credit_score(customer_id):
    """
    Calculates credit score based on historical loan data.
    """
    try:
        customer = Customer.objects.get(customer_id=customer_id)
        loans = Loan.objects.filter(customer=customer)
        
        # 1. Check Sum of current loans vs approved limit
        # "Current loans" interpreted as loans that are not yet fully paid/closed.
        # However, for simplicity given schema, let's assume 'end_date' > today is active.
        current_loans = loans.filter(end_date__gt=date.today())
        current_loans_sum = current_loans.aggregate(Sum('loan_amount'))['loan_amount__sum'] or 0
        
        if current_loans_sum > customer.approved_limit:
            return 0
            
        # 2. Calculate components
        past_loans_paid_on_time_count = 0
        for loan in loans:
            if loan.emis_paid_on_time >= loan.tenure: # Assuming fully paid if on-time emis >= tenure
                past_loans_paid_on_time_count += 1
                
        num_loans_taken = loans.count()
        
        # Activity in current year
        current_year = date.today().year
        loans_current_year = loans.filter(start_date__year=current_year).count()
        
        # Approved volume (Total loan amount ever taken?)
        # Specification says "Loan approved volume" as a component. Assuming higher volume = better?
        total_loan_volume = loans.aggregate(Sum('loan_amount'))['loan_amount__sum'] or 0

        # Heuristic Calculation
        # Start base 50
        score = 50
        
        # Add points for good behavior
        score += (past_loans_paid_on_time_count * 10)
        
        # Add points for experience
        score += (num_loans_taken * 5)
        
        # Adjust for volume (maybe +1 per 10k?)
        score += int(total_loan_volume / 100000)
        
        # Deduct for too much recent activity?
        # score -= (loans_current_year * 5)
        
        # Cap at 100
        if score > 100:
            score = 100
            
        return score
        
    except Customer.DoesNotExist:
        return 0
    except Exception as e:
        print(f"Error calculating credit score: {e}")
        return 0

def check_loan_eligibility(customer_id, loan_amount, interest_rate, tenure):
    """
    Checks if a loan can be approved.
    Returns dict: {approved: bool, corrected_interest_rate: float, ...}
    """
    try:
        customer = Customer.objects.get(customer_id=customer_id)
        credit_score = calculate_credit_score(customer_id)
        
        approved = False
        corrected_interest_rate = interest_rate
        
        # Slab Logic
        if credit_score > 50:
            approved = True
        elif 50 >= credit_score > 30:
            if interest_rate > 12:
                approved = True
            else:
                approved = True
                corrected_interest_rate = 12.0 # Minimum for this slab (assuming correction to MIN of acceptable) -- wait, prompt says "correct... 8% -> 16% (lowest of slab)". So if slab requires >12, and input is <12, correct to 12.
        elif 30 >= credit_score > 10:
             if interest_rate > 16:
                approved = True
             else:
                approved = True
                corrected_interest_rate = 16.0
        elif credit_score <= 10:
            approved = False

        # EMI Eligibility Check
        # Calculate current EMIs
        active_loans = Loan.objects.filter(customer=customer, end_date__gt=date.today())
        current_emis_sum = active_loans.aggregate(Sum('monthly_repayment'))['monthly_repayment__sum'] or 0
        
        # Calculate new EMI
        # Formula: E = P * r * (1+r)^n / ((1+r)^n - 1)
        # r = monthly interest rate = (corrected_rate / 12) / 100
        r = (corrected_interest_rate / 12) / 100
        if r > 0:
            new_emi = loan_amount * r * ((1 + r)**tenure) / (((1 + r)**tenure) - 1)
        else:
            new_emi = loan_amount / tenure
            
        if (float(current_emis_sum) + new_emi) > (float(customer.monthly_salary) * 0.5):
            approved = False
            
        return {
            "customer_id": customer_id,
            "approval": approved,
            "interest_rate": interest_rate,
            "corrected_interest_rate": corrected_interest_rate,
            "tenure": tenure,
            "monthly_installment": new_emi
        }

    except Customer.DoesNotExist:
         return None
    except Exception as e:
        print(f"Error checking eligibility: {e}")
        return None
