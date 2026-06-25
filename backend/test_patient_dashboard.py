#!/usr/bin/env python3
"""
Test script for patient dashboard API
"""
import requests
import json
import sys
import os

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
import django
django.setup()

from django.contrib.auth import get_user_model
from users.models import UserRole
from healthcare.models import Patient, Appointment, Prescription, HealthMetric
from django.utils import timezone
from datetime import date, timedelta

User = get_user_model()

def create_test_data():
    """Create test data for a patient"""
    print("Creating test data...")
    
    # Create a test user
    user, created = User.objects.get_or_create(
        email='test.patient@example.com',
        defaults={
            'first_name': 'Test',
            'last_name': 'Patient',
            'is_active': True,
            'username': 'test.patient@example.com'
        }
    )
    
    # Ensure first_name and last_name are set
    if created or not user.first_name or not user.last_name:
        user.first_name = 'Test'
        user.last_name = 'Patient'
        user.save()
    
    if created:
        print(f"Created test user: {user.email}")
    
    # Create patient role if it doesn't exist
    role, created = UserRole.objects.get_or_create(
        user=user,
        role='patient',
        defaults={'is_verified': True, 'is_primary': True}
    )
    
    if created:
        print(f"Created patient role for user")
    
    # Create patient record
    patient, created = Patient.objects.get_or_create(
        user=user,
        defaults={
            'blood_type': 'O+',
            'emergency_contact_name': 'Emergency Contact',
            'emergency_contact_phone': '+251911234567'
        }
    )
    
    if created:
        print(f"Created patient record: {patient.user.get_full_name()}")
    
    # Create test appointments
    today = timezone.now().date()
    appointments_data = [
        {
            'patient': patient,
            'title': 'Cardiology Follow-up',
            'description': 'Routine heart checkup',
            'appointment_type': 'follow_up',
            'scheduled_date': today + timedelta(days=7),
            'scheduled_time': '10:00:00',
            'status': 'confirmed',
            'doctor_name': 'Dr. Sarah Johnson',
            'facility_name': 'City General Hospital',
            'notes': 'Bring previous test results'
        },
        {
            'patient': patient,
            'title': 'Annual Checkup',
            'description': 'General health assessment',
            'appointment_type': 'routine_checkup',
            'scheduled_date': today + timedelta(days=14),
            'scheduled_time': '14:30:00',
            'status': 'scheduled',
            'doctor_name': 'Dr. Michael Chen',
            'facility_name': 'Community Health Center',
            'notes': 'Fasting required (12 hours)'
        }
    ]
    
    for appt_data in appointments_data:
        appointment, created = Appointment.objects.get_or_create(
            patient=patient,
            doctor_name=appt_data['doctor_name'],
            scheduled_date=appt_data['scheduled_date'],
            defaults=appt_data
        )
        if created:
            print(f"Created appointment: {appointment.doctor_name}")
    
    # Create test prescriptions
    prescriptions_data = [
        {
            'patient': patient,
            'medication_name': 'Lisinopril',
            'dosage': '10mg',
            'frequency': 'Once daily',
            'quantity': '30 tablets',
            'prescribed_by': 'Dr. Sarah Johnson',
            'prescribed_date': today - timedelta(days=30),
            'expiry_date': today + timedelta(days=60),
            'status': 'active',
            'instructions': 'Take in the morning with food'
        },
        {
            'patient': patient,
            'medication_name': 'Metformin',
            'dosage': '500mg',
            'frequency': 'Twice daily',
            'quantity': '60 tablets',
            'prescribed_by': 'Dr. Michael Chen',
            'prescribed_date': today - timedelta(days=15),
            'expiry_date': today + timedelta(days=45),
            'status': 'active',
            'instructions': 'Take with meals'
        }
    ]
    
    for rx_data in prescriptions_data:
        prescription, created = Prescription.objects.get_or_create(
            patient=patient,
            medication_name=rx_data['medication_name'],
            prescribed_date=rx_data['prescribed_date'],
            defaults=rx_data
        )
        if created:
            print(f"Created prescription: {prescription.medication_name}")
    
    # Create test health metrics
    metrics_data = [
        {
            'patient': patient,
            'metric_type': 'blood_pressure',
            'value': '120',
            'unit': 'mmHg',
            'status': 'normal',
            'measured_at': timezone.now() - timedelta(days=1)
        },
        {
            'patient': patient,
            'metric_type': 'heart_rate',
            'value': '72',
            'unit': 'bpm',
            'status': 'normal',
            'measured_at': timezone.now() - timedelta(days=1)
        },
        {
            'patient': patient,
            'metric_type': 'weight',
            'value': '70',
            'unit': 'kg',
            'status': 'stable',
            'measured_at': timezone.now() - timedelta(days=5)
        },
        {
            'patient': patient,
            'metric_type': 'temperature',
            'value': '36.5',
            'unit': '°C',
            'status': 'normal',
            'measured_at': timezone.now() - timedelta(days=2)
        }
    ]
    
    for metric_data in metrics_data:
        metric, created = HealthMetric.objects.get_or_create(
            patient=patient,
            metric_type=metric_data['metric_type'],
            measured_at=metric_data['measured_at'],
            defaults=metric_data
        )
        if created:
            print(f"Created health metric: {metric.metric_type}")
    
    return user

def test_api_endpoint(user):
    """Test the patient dashboard API endpoint"""
    print("\nTesting API endpoint...")
    
    # First, we need to get an access token
    # For this test, we'll simulate the login process
    login_data = {
        'email': user.email,
        'password': 'testpass123'  # You might need to set this password
    }
    
    try:
        # Test the my_dashboard endpoint
        api_url = 'http://127.0.0.1:8000/api/healthcare/patients/my_dashboard/'
        
        # For testing purposes, we'll make a direct request
        # In a real scenario, you'd need to authenticate first
        print(f"Testing endpoint: {api_url}")
        print("Note: This test requires the Django server to be running")
        print("and the user to be authenticated with a valid token")
        
        # You can test this manually by:
        # 1. Starting the Django server: python manage.py runserver
        # 2. Getting an access token through the login API
        # 3. Making a request to the dashboard endpoint with the token
        
        print("\nTo test manually:")
        print("1. Start the server: python manage.py runserver")
        print("2. Login to get a token")
        print("3. Test the endpoint with curl:")
        print(f"   curl -H 'Authorization: Bearer YOUR_TOKEN' {api_url}")
        
    except Exception as e:
        print(f"Error testing API: {e}")

def main():
    print("Patient Dashboard API Test")
    print("=" * 40)
    
    # Create test data
    user = create_test_data()
    
    # Test the API endpoint
    test_api_endpoint(user)
    
    print("\nTest completed!")
    print(f"Test user email: {user.email}")
    print("You can now test the API manually or through the frontend")

if __name__ == '__main__':
    main() 