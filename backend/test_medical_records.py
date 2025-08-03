#!/usr/bin/env python3
"""
Test script for creating medical records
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
from healthcare.models import Patient, MedicalRecord, HealthcareFacility
from django.utils import timezone
from datetime import date, timedelta

User = get_user_model()

def create_test_medical_records():
    """Create test medical records for the patient"""
    print("Creating test medical records...")
    
    # Get the test patient
    try:
        user = User.objects.get(email='test.patient@example.com')
        patient = Patient.objects.get(user=user)
    except (User.DoesNotExist, Patient.DoesNotExist):
        print("Test patient not found. Please run test_patient_dashboard.py first.")
        return
    
    # Create a test healthcare facility
    facility, created = HealthcareFacility.objects.get_or_create(
        facility_id='TEST001',
        defaults={
            'name': 'City General Hospital',
            'facility_type': 'hospital',
            'address': '123 Main Street, Addis Ababa',
            'city': 'Addis Ababa',
            'region': 'Addis Ababa',
            'phone_number': '+251911234567',
            'email': 'info@citygeneral.et',
            'administrator_name': 'Dr. Admin',
            'administrator_contact': '+251911234568',
            'administrator_email': 'admin@citygeneral.et',
            'registration_status': 'active'
        }
    )
    
    if created:
        print(f"Created healthcare facility: {facility.name}")
    
    # Create test medical records
    records_data = [
        {
            'patient': patient,
            'record_type': 'consultation',
            'title': 'Cardiology Consultation',
            'description': 'Routine heart checkup and blood pressure monitoring',
            'provider_name': 'Dr. Sarah Johnson',
            'provider_id': 'CARD001',
            'originating_facility': facility,
            'diagnosis': 'Hypertension - Well Controlled',
            'symptoms': ['Elevated blood pressure', 'Occasional headaches'],
            'treatment': 'Continue current medication regimen with lifestyle modifications',
            'notes': 'Blood pressure stable at 120/80. Patient reports no side effects from current medications. Recommended regular exercise and low-sodium diet.',
            'visit_date': date.today() - timedelta(days=7),
        },
        {
            'patient': patient,
            'record_type': 'lab_result',
            'title': 'Complete Blood Count Results',
            'description': 'Routine blood work for health assessment',
            'provider_name': 'Dr. Michael Chen',
            'provider_id': 'LAB001',
            'originating_facility': facility,
            'diagnosis': 'Normal blood count',
            'notes': 'All parameters within normal range. No abnormalities detected.',
            'visit_date': date.today() - timedelta(days=10),
        },
        {
            'patient': patient,
            'record_type': 'prescription',
            'title': 'Medication Prescription',
            'description': 'Prescription for hypertension management',
            'provider_name': 'Dr. Sarah Johnson',
            'provider_id': 'CARD001',
            'originating_facility': facility,
            'treatment': 'Lisinopril 10mg daily, Amlodipine 5mg daily',
            'notes': 'Prescribed for blood pressure control. Take in the morning with food.',
            'visit_date': date.today() - timedelta(days=7),
        },
        {
            'patient': patient,
            'record_type': 'vaccination',
            'title': 'COVID-19 Vaccination',
            'description': 'Second dose of COVID-19 vaccine',
            'provider_name': 'Dr. Maria Rodriguez',
            'provider_id': 'VACC001',
            'originating_facility': facility,
            'notes': 'Patient received second dose of COVID-19 vaccine. No adverse reactions reported.',
            'visit_date': date.today() - timedelta(days=30),
        },
        {
            'patient': patient,
            'record_type': 'imaging',
            'title': 'Chest X-Ray',
            'description': 'Routine chest imaging for cardiac assessment',
            'provider_name': 'Dr. Sarah Johnson',
            'provider_id': 'CARD001',
            'originating_facility': facility,
            'diagnosis': 'Normal chest X-ray',
            'notes': 'No abnormalities detected. Heart size and lung fields appear normal.',
            'visit_date': date.today() - timedelta(days=14),
        },
        {
            'patient': patient,
            'record_type': 'emergency',
            'title': 'Emergency Room Visit',
            'description': 'Emergency visit for chest pain evaluation',
            'provider_name': 'Dr. Emergency Doctor',
            'provider_id': 'ER001',
            'originating_facility': facility,
            'diagnosis': 'Non-cardiac chest pain',
            'symptoms': ['Chest pain', 'Shortness of breath', 'Anxiety'],
            'treatment': 'Pain management and anxiety relief. Ruled out cardiac event.',
            'notes': 'Patient presented with chest pain. ECG and cardiac enzymes normal. Diagnosed as anxiety-related chest pain.',
            'visit_date': date.today() - timedelta(days=45),
        },
        {
            'patient': patient,
            'record_type': 'surgery',
            'title': 'Appendectomy',
            'description': 'Laparoscopic appendectomy for acute appendicitis',
            'provider_name': 'Dr. Surgery Specialist',
            'provider_id': 'SURG001',
            'originating_facility': facility,
            'diagnosis': 'Acute appendicitis',
            'symptoms': ['Abdominal pain', 'Nausea', 'Fever'],
            'treatment': 'Laparoscopic appendectomy performed successfully',
            'notes': 'Surgery completed without complications. Patient recovered well.',
            'visit_date': date.today() - timedelta(days=90),
        },
        {
            'patient': patient,
            'record_type': 'consultation',
            'title': 'Diabetes Management',
            'description': 'Follow-up consultation for diabetes management',
            'provider_name': 'Dr. Michael Chen',
            'provider_id': 'ENDO001',
            'originating_facility': facility,
            'diagnosis': 'Type 2 Diabetes - Controlled',
            'symptoms': ['Elevated blood sugar'],
            'treatment': 'Metformin 500mg twice daily, dietary modifications',
            'notes': 'Blood sugar levels well controlled with current treatment. Continue monitoring.',
            'visit_date': date.today() - timedelta(days=20),
        },
    ]
    
    created_count = 0
    for record_data in records_data:
        record, created = MedicalRecord.objects.get_or_create(
            patient=patient,
            title=record_data['title'],
            visit_date=record_data['visit_date'],
            defaults=record_data
        )
        if created:
            print(f"Created medical record: {record.title}")
            created_count += 1
    
    print(f"\nCreated {created_count} new medical records")
    print(f"Total medical records for patient: {MedicalRecord.objects.filter(patient=patient).count()}")

def main():
    print("Medical Records Test")
    print("=" * 40)
    
    create_test_medical_records()
    
    print("\nTest completed!")
    print("You can now test the medical records page in the frontend")

if __name__ == '__main__':
    main() 