#!/usr/bin/env python
"""
Test script for Fayda ID Emergency Access System
Creates test patients with emergency plans and contacts
"""

import os
import sys
import django
from datetime import datetime

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from healthcare.models import Patient, EmergencyPlan, EmergencyContact
from users.models import User

User = get_user_model()

def create_test_patients():
    """Create test patients with emergency data"""
    
    # Test Patient 1 - John Doe
    try:
        user1 = User.objects.create_user(
            username='john.doe',
            email='john.doe@example.com',
            password='testpass123',
            first_name='John',
            last_name='Doe',
            emed_id='1234567890',  # This will be the Fayda ID
            is_active=True
        )
        
        patient1 = Patient.objects.create(
            user=user1,
            blood_type='O+',
            allergies=['Penicillin', 'Shellfish', 'Latex'],
            chronic_conditions=['Hypertension', 'Type 2 Diabetes'],
            current_medications=['Lisinopril 10mg', 'Metformin 500mg', 'Aspirin 81mg']
        )
        
        # Create emergency plan with consent enabled
        emergency_plan1 = EmergencyPlan.objects.create(
            patient=patient1,
            blood_type='O+',
            allergies=['Penicillin', 'Shellfish', 'Latex'],
            chronic_conditions=['Hypertension', 'Type 2 Diabetes'],
            emergency_instructions='Patient has severe allergic reactions. Use epinephrine if needed.',
            do_not_resuscitate=False,
            organ_donor=True,
            current_medications=['Lisinopril 10mg', 'Metformin 500mg', 'Aspirin 81mg'],
            recent_surgeries=['Appendectomy 2020', 'Cataract surgery 2022'],
            allow_emergency_access=True  # Enable emergency access
        )
        
        # Create emergency contacts
        EmergencyContact.objects.create(
            patient=patient1,
            name='Sarah Doe',
            relationship='Spouse',
            phone_number='+251-911-123456',
            email='sarah.doe@example.com',
            is_primary=True,
            can_access_medical_info=True
        )
        
        EmergencyContact.objects.create(
            patient=patient1,
            name='Dr. Michael Smith',
            relationship='Primary Care Physician',
            phone_number='+251-911-789012',
            email='dr.smith@hospital.com',
            is_primary=False,
            can_access_medical_info=True
        )
        
        print(f"✅ Created test patient: {user1.get_full_name()} (Fayda ID: {user1.emed_id})")
        
    except Exception as e:
        print(f"❌ Error creating patient 1: {e}")
    
    # Test Patient 2 - Jane Smith
    try:
        user2 = User.objects.create_user(
            username='jane.smith',
            email='jane.smith@example.com',
            password='testpass123',
            first_name='Jane',
            last_name='Smith',
            emed_id='9876543210',  # This will be the Fayda ID
            is_active=True
        )
        
        patient2 = Patient.objects.create(
            user=user2,
            blood_type='A-',
            allergies=['Peanuts', 'Bee stings'],
            chronic_conditions=['Asthma', 'Migraine'],
            current_medications=['Albuterol inhaler', 'Sumatriptan 50mg']
        )
        
        # Create emergency plan with consent enabled
        emergency_plan2 = EmergencyPlan.objects.create(
            patient=patient2,
            blood_type='A-',
            allergies=['Peanuts', 'Bee stings'],
            chronic_conditions=['Asthma', 'Migraine'],
            emergency_instructions='Patient has severe peanut allergy. Keep epinephrine auto-injector nearby.',
            do_not_resuscitate=False,
            organ_donor=False,
            current_medications=['Albuterol inhaler', 'Sumatriptan 50mg'],
            recent_surgeries=['Tonsillectomy 2019'],
            allow_emergency_access=True  # Enable emergency access
        )
        
        # Create emergency contacts
        EmergencyContact.objects.create(
            patient=patient2,
            name='Robert Smith',
            relationship='Husband',
            phone_number='+251-911-456789',
            email='robert.smith@example.com',
            is_primary=True,
            can_access_medical_info=True
        )
        
        EmergencyContact.objects.create(
            patient=patient2,
            name='Dr. Emily Johnson',
            relationship='Allergist',
            phone_number='+251-911-654321',
            email='dr.johnson@allergy.com',
            is_primary=False,
            can_access_medical_info=True
        )
        
        print(f"✅ Created test patient: {user2.get_full_name()} (Fayda ID: {user2.emed_id})")
        
    except Exception as e:
        print(f"❌ Error creating patient 2: {e}")
    
    # Test Patient 3 - No Emergency Access (for testing consent)
    try:
        user3 = User.objects.create_user(
            username='mike.wilson',
            email='mike.wilson@example.com',
            password='testpass123',
            first_name='Mike',
            last_name='Wilson',
            emed_id='5556667777',  # This will be the Fayda ID
            is_active=True
        )
        
        patient3 = Patient.objects.create(
            user=user3,
            blood_type='B+',
            allergies=[],
            chronic_conditions=['High Cholesterol'],
            current_medications=['Atorvastatin 20mg']
        )
        
        # Create emergency plan with consent DISABLED
        emergency_plan3 = EmergencyPlan.objects.create(
            patient=patient3,
            blood_type='B+',
            allergies=[],
            chronic_conditions=['High Cholesterol'],
            emergency_instructions='No special instructions.',
            do_not_resuscitate=False,
            organ_donor=False,
            current_medications=['Atorvastatin 20mg'],
            recent_surgeries=[],
            allow_emergency_access=False  # Disable emergency access
        )
        
        # Create emergency contacts
        EmergencyContact.objects.create(
            patient=patient3,
            name='Lisa Wilson',
            relationship='Wife',
            phone_number='+251-911-111222',
            email='lisa.wilson@example.com',
            is_primary=True,
            can_access_medical_info=True
        )
        
        print(f"✅ Created test patient: {user3.get_full_name()} (Fayda ID: {user3.emed_id}) - NO EMERGENCY ACCESS")
        
    except Exception as e:
        print(f"❌ Error creating patient 3: {e}")

def print_test_qr_codes():
    """Print test QR codes for the created patients"""
    print("\n" + "="*60)
    print("🧪 TEST FAYDA ID QR CODES")
    print("="*60)
    
    users = User.objects.filter(emed_id__isnull=False)
    
    for user in users:
        # Create QR code format: Fayda://{fayda_id}/{name}/{other_info}/{timestamp}
        qr_data = f"Fayda://{user.emed_id}/{user.get_full_name()}/Test Patient/{datetime.now().isoformat()}"
        
        print(f"\n👤 {user.get_full_name()}")
        print(f"🆔 Fayda ID: {user.emed_id}")
        print(f"📱 QR Code Data: {qr_data}")
        
        # Check emergency access status
        try:
            patient = user.patient_profile
            if hasattr(patient, 'emergency_plan'):
                status = "✅ ENABLED" if patient.emergency_plan.allow_emergency_access else "❌ DISABLED"
                print(f"🚨 Emergency Access: {status}")
            else:
                print(f"🚨 Emergency Access: ❌ NO PLAN")
        except:
            print(f"🚨 Emergency Access: ❌ NO PATIENT PROFILE")

def main():
    """Main function"""
    print("🚀 Creating test data for Fayda ID Emergency Access System...")
    print("="*60)
    
    # Create test patients
    create_test_patients()
    
    # Print test QR codes
    print_test_qr_codes()
    
    print("\n" + "="*60)
    print("✅ Test data creation completed!")
    print("="*60)
    print("\n📋 NEXT STEPS:")
    print("1. Start the frontend: npm run dev")
    print("2. Go to http://localhost:3000/emergency")
    print("3. Use the QR codes above to test emergency access")
    print("4. Test manual Fayda ID entry with the IDs above")
    print("\n🧪 TEST SCENARIOS:")
    print("• Scan QR codes for John Doe (1234567890) - Should work")
    print("• Scan QR codes for Jane Smith (9876543210) - Should work")
    print("• Scan QR codes for Mike Wilson (5556667777) - Should be denied")
    print("• Try invalid Fayda IDs - Should be denied")

if __name__ == '__main__':
    main() 