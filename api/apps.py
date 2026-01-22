from django.apps import AppConfig


class ApiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'api'

    def ready(self):
        import sys
        
        # Only run this logic if we are running the server
        # This prevents issues during migrate/makemigrations where tables might not exist
        if 'runserver' not in sys.argv:
            return

        from db import check_connection
        check_connection()
        
        try:
            from django.db.utils import OperationalError, ProgrammingError
            from .models import Customer
            if Customer.objects.exists():
                print("Data already exists. Skipping ingestion.")
            else:
                print("Database empty. Triggering automatic ingestion...")
                from .ingestion import ingest_data
                ingest_data()
        except (OperationalError, ProgrammingError):
            print("Database tables not ready yet. Skipping ingestion check.")
        except Exception as e:
            print(f"Error checking/ingesting data on startup: {e}")
