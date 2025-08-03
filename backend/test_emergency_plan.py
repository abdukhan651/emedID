#!/usr/bin/env python3
"""
Test script for creating emergency plan data
"""
import sys
import os

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
import django
django.setup()

from django.contrib.auth import get_user_model
from healthcare.models import Patient, EmergencyPlan, EmergencyContact
from django.utils import timezone
from datetime import date

User = get_user_model()

def create_test_emergency_plan():
    """Create test emergency plan for the patient"""
    print("Creating test emergency plan...")
    
    # Get the test patient
    try:
        user = User.objects.get(email='test.patient@example.com')
        patient = Patient.objects.get(user=user)
    except (User.DoesNotExist, Patient.DoesNotExist):
        print("Test patient not found. Please run test_patient_dashboard.py first.")
        return
    
    # Create or update emergency plan
    emergency_plan, created = EmergencyPlan.objects.get_or_create(
        patient=patient,
        defaults={
            'blood_type': 'O+',
            'allergies': ['Penicillin', 'Peanuts', 'Latex'],
            'chronic_conditions': ['Type 2 Diabetes', 'Hypertension', 'Asthma'],
            'emergency_instructions': 'In case of emergency, contact primary care physician Dr. Sarah Johnson. Patient has diabetes and hypertension. Check blood sugar and blood pressure immediately.',
            'do_not_resuscitate': False,
            'organ_donor': True,
            'current_medications': ['Metformin 500mg twice daily', 'Amlodipine 5mg daily', 'Albuterol inhaler as needed'],
            'recent_surgeries': ['Appendectomy - 2023', 'Cataract surgery - 2022'],
        }
    )
    
    if created:
        print(f"Created emergency plan for patient: {patient.user.get_full_name()}")
    else:
        print(f"Emergency plan already exists for patient: {patient.user.get_full_name()}")
    
    # Create emergency contacts
    contacts_data = [
        {
            'name': 'Dr. Sarah Johnson',
            'relationship': 'Primary Care Physician',
            'phone_number': '+251911123456',
            'email': 'dr.johnson@cityhospital.et',
            'is_primary': True,
            'can_access_medical_info': True,
        },
        {
            'name': 'Alemayehu Bekele',
            'relationship': 'Spouse',
            'phone_number': '+251922234567',
            'email': 'alemu.bekele@email.com',
            'is_primary': False,
            'can_access_medical_info': True,
        },
        {
            'name': 'Dr. Michael Chen',
            'relationship': 'Cardiologist',
            'phone_number': '+251933345678',
            'email': 'dr.chen@cardiology.et',
            'is_primary': False,
            'can_access_medical_info': True,
        },
        {
            'name': 'Kidist Haile',
            'relationship': 'Daughter',
            'phone_number': '+251944456789',
            'email': 'kidist.haile@email.com',
            'is_primary': False,
            'can_access_medical_info': False,
        },
    ]
    
    created_contacts = 0
    for contact_data in contacts_data:
        contact, created = EmergencyContact.objects.get_or_create(
            patient=patient,
            name=contact_data['name'],
            defaults=contact_data
        )
        if created:
            print(f"Created emergency contact: {contact.name}")
            created_contacts += 1
    
    print(f"\nCreated {created_contacts} new emergency contacts")
    print(f"Total emergency contacts for patient: {EmergencyContact.objects.filter(patient=patient).count()}")

def main():
    print("Emergency Plan Test")
    print("=" * 40)
    
    create_test_emergency_plan()
    
    print("\nTest completed!")
    print("You can now test the emergency plan page in the frontend")

if __name__ == '__main__':
    main() 