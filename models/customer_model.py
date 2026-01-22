from django.db import models

class Customer(models.Model):
    """
    Customer model representing a client in the system.
    """
    customer_id = models.AutoField(primary_key=True)
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    age = models.IntegerField(default=0)
    phone_number = models.CharField(max_length=20)
    monthly_salary = models.DecimalField(max_digits=12, decimal_places=2)
    approved_limit = models.DecimalField(max_digits=12, decimal_places=2)
    current_debt = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    
    # Keeping created_at mostly for audit even if not explicitly asked, 
    # but excluding it if strict strict adherence is preferred. 
    # The prompt asked for specific fields, I'll stick to them + best practices if implied.
    # The user list is specific. I will stick to the list + id (customer_id).

    class Meta:
        db_table = 'customers'
        ordering = ['customer_id']
        app_label = 'api'

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.customer_id})"
