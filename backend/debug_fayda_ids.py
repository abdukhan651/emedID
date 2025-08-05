#!/usr/bin/env python
"""
Debug script to check Fayda IDs in the database
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from users.models import User
from healthcare.models import Patient, EmergencyPlan

def check_fayda_ids():
    """Check all Fayda IDs in the database"""
    print("🔍 Checking Fayda IDs in database...")
    print("="*50)
    
    # Get all users with emed_id (Fayda ID)
    users = User.objects.filter(emed_id__isnull=False)
    
    if not users.exists():
        print("❌ No users with Fayda IDs found!")
        return
    
    print(f"✅ Found {users.count()} users with Fayda IDs:")
    print()
    
    for user in users:
        print(f"👤 {user.get_full_name()}")
        print(f"   🆔 Fayda ID: {user.emed_id}")
        print(f"   📧 Email: {user.email}")
        print(f"   ✅ Active: {user.is_active}")
        
        # Check if user has patient profile
        try:
            patient = user.patient_profile
            print(f"   🏥 Has Patient Profile: ✅")
            
            # Check emergency plan
            try:
                emergency_plan = patient.emergency_plan
                print(f"   🚨 Has Emergency Plan: ✅")
                print(f"   🔓 Emergency Access Enabled: {'✅' if emergency_plan.allow_emergency_access else '❌'}")
            except EmergencyPlan.DoesNotExist:
                print(f"   🚨 Has Emergency Plan: ❌")
                
        except Patient.DoesNotExist:
            print(f"   🏥 Has Patient Profile: ❌")
        
        print()

def test_fayda_validation(fayda_id):
    """Test Fayda ID validation"""
    print(f"🧪 Testing Fayda ID validation for: {fayda_id}")
    print("="*50)
    
    # Check if user exists
    try:
        user = User.objects.get(emed_id=fayda_id)
        print(f"✅ User found: {user.get_full_name()}")
        print(f"   Active: {user.is_active}")
        
        if not user.is_active:
            print("❌ User is not active - this would cause validation to fail")
            return False
            
        # Check patient profile
        try:
            patient = user.patient_profile
            print(f"✅ Patient profile found")
            
            # Check emergency plan
            try:
                emergency_plan = patient.emergency_plan
                print(f"✅ Emergency plan found")
                print(f"   Emergency access enabled: {emergency_plan.allow_emergency_access}")
                return emergency_plan.allow_emergency_access
            except EmergencyPlan.DoesNotExist:
                print("❌ No emergency plan found")
                return False
                
        except Patient.DoesNotExist:
            print("❌ No patient profile found")
            return False
            
    except User.DoesNotExist:
        print(f"❌ User with Fayda ID '{fayda_id}' not found")
        return False

def main():
    """Main function"""
    print("🚀 Fayda ID Debug Tool")
    print("="*50)
    
    # Check all Fayda IDs
    check_fayda_ids()
    
    # Test specific Fayda IDs
    test_ids = ['1234567890', '9876543210', '5556667777', 'EMD-4450', 'EMD-2334', 'EMD-1953', 'INVALID123']
    
    print("\n🧪 Testing specific Fayda IDs:")
    print("="*50)
    
    for test_id in test_ids:
        print(f"\nTesting: {test_id}")
        result = test_fayda_validation(test_id)
        print(f"Result: {'✅ Valid' if result else '❌ Invalid'}")
        print("-" * 30)

if __name__ == '__main__':
    main() 