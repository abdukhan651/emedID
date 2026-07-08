from datetime import date, time
from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from users.models import UserRole
from healthcare.models import Patient, Appointment

User = get_user_model()

class AppointmentAPITest(TestCase):
    """Unit test suite for Appointment creation, scheduling, and listing APIs"""

    def setUp(self):
        self.client = APIClient()
        self.patient_user = User.objects.create_user(
            username='appointment_patient',
            email='patient_appt@example.com',
            password='Password123!',
            first_name='Appt',
            last_name='Patient'
        )
        UserRole.objects.create(user=self.patient_user, role=User.Role.PATIENT, is_primary=True)
        self.patient = Patient.objects.create(user=self.patient_user, blood_type='O-')

        self.appointment = Appointment.objects.create(
            patient=self.patient,
            title='General Checkup',
            description='Annual routine health checkup',
            appointment_type='routine_checkup',
            scheduled_date=date.today(),
            scheduled_time=time(10, 0),
            duration=30,
            doctor_name='Dr. Kebede',
            facility_name='Black Lion Hospital',
            status='scheduled'
        )

    def test_appointment_model_creation(self):
        """Test appointment attributes and status"""
        self.assertEqual(self.appointment.appointment_type, 'routine_checkup')
        self.assertEqual(self.appointment.duration, 30)
        self.assertEqual(self.appointment.status, 'scheduled')

    def test_appointment_listing_api(self):
        """Test fetching appointments list via API"""
        self.client.force_authenticate(user=self.patient_user)
        response = self.client.get('/api/healthcare/appointments/')
        self.assertIn(response.status_code, [200, 201])
        data = response.data.get('results', response.data)
        self.assertTrue(len(data) >= 1)
