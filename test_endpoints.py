import os
import django

# Setup Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django.setup()

from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from finance.models import FinanceRecord

User = get_user_model()

def run_tests():
    print("--- STARTING API VERIFICATION ---")
    
    # 1. Setup Test Users with specific roles
    admin_user, _ = User.objects.get_or_create(username='test_admin', defaults={'role': 'Admin'})
    admin_user.role = 'Admin' 
    admin_user.save()
    
    analyst_user, _ = User.objects.get_or_create(username='test_analyst', defaults={'role': 'Analyst'})
    analyst_user.role = 'Analyst'
    analyst_user.save()

    viewer_user, _ = User.objects.get_or_create(username='test_viewer', defaults={'role': 'Viewer'})
    viewer_user.role = 'Viewer'
    viewer_user.save()

    # Clear previously created records for test_admin to ensure pristine dashboard aggregations
    FinanceRecord.objects.filter(user=admin_user).delete()

    client = APIClient()
    
    print("\n[TEST 1] RBAC Security - Viewer Access")
    client.force_authenticate(user=viewer_user)
    res = client.get('/api/finance/records/')
    print(f" > GET /records/ as Viewer -> Status {res.status_code} (Expected: 403 Forbidden)")

    print("\n[TEST 2] RBAC Security - Analyst Access")
    client.force_authenticate(user=analyst_user)
    res = client.get('/api/finance/records/')
    print(f" > GET /records/ as Analyst -> Status {res.status_code} (Expected: 200 OK)")
    
    res = client.post('/api/finance/records/', {
        "amount": "100.00", "transaction_type": "income", "category": "Test", "date": "2026-04-05"
    }, format='json')
    print(f" > POST /records/ as Analyst -> Status {res.status_code} (Expected: 403 Forbidden)")

    print("\n[TEST 3] RBAC Security - Admin Access (Create Records)")
    client.force_authenticate(user=admin_user)
    res1 = client.post('/api/finance/records/', {
        "amount": "5000.00", "transaction_type": "income", "category": "Salary", "date": "2026-04-01", "notes": "April Salary"
    }, format='json')
    print(f" > POST Record 1 (Income 5000) as Admin -> Status {res1.status_code} (Expected: 201 Created)")

    res2 = client.post('/api/finance/records/', {
        "amount": "1500.00", "transaction_type": "expense", "category": "Rent", "date": "2026-04-02", "notes": "April Rent"
    }, format='json')
    print(f" > POST Record 2 (Expense 1500) as Admin -> Status {res2.status_code} (Expected: 201 Created)")

    res3 = client.post('/api/finance/records/', {
        "amount": "250.50", "transaction_type": "expense", "category": "Groceries", "date": "2026-04-05", "notes": "Groceries run"
    }, format='json')
    print(f" > POST Record 3 (Expense 250.50) as Admin -> Status {res3.status_code} (Expected: 201 Created)")

    print("\n[TEST 4] Dashboard Aggregations Engine")
    res = client.get('/api/finance/records/dashboard_summary/')
    print(f" > GET /dashboard_summary/ as Admin -> Status {res.status_code} (Expected: 200 OK)")
    print("\nDashboard Data Results:")
    import json
    print(json.dumps(res.json(), indent=2))
    print("---------------------------------")
    print("Is net_balance correct? 5000.00 - 1500.00 - 250.50 = 3249.50")
    print("If you see 3249.50 for net_balance, the project is a RESOUNDING SUCCESS!")

if __name__ == '__main__':
    run_tests()
