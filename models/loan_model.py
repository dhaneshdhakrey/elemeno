from django.db import models
from .customer_model import Customer

class Loan(models.Model):
    """
    Loan model representing a loan taken by a customer.
    """
    customer = models.ForeignKey(
        Customer, 
        on_delete=models.CASCADE, 
        related_name='loans'
    )
    loan_id = models.AutoField(primary_key=True)
    loan_amount = models.DecimalField(max_digits=12, decimal_places=2)
    tenure = models.IntegerField(help_text="Tenure in months")
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2, help_text="Annual interest rate in percentage")
    monthly_repayment = models.DecimalField(max_digits=12, decimal_places=2, db_column='monthly_emi')
    emis_paid_on_time = models.IntegerField(default=0)
    start_date = models.DateField()
    end_date = models.DateField()

    class Meta:
        db_table = 'loans'
        ordering = ['-start_date']
        app_label = 'api'

    def __str__(self):
        return f"Loan {self.loan_id} ({self.customer.first_name})"
