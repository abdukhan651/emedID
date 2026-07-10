from datetime import date
from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from users.models import UserRole
from healthcare.models import Patient, Prescription

User = get_user_model()

class PrescriptionModelTest(TestCase):
    """Unit test suite for Prescription creation and management"""

    def setUp(self):
        self.client = APIClient()
        self.patient_user = User.objects.create_user(
            username='rx_test_patient',
            email='rx_patient@example.com',
            password='Password123!',
            first_name='Rx',
            last_name='Patient'
        )
        UserRole.objects.create(user=self.patient_user, role=User.Role.PATIENT, is_primary=True)
        self.patient = Patient.objects.create(user=self.patient_user, blood_type='A-')

        self.prescription = Prescription.objects.create(
            patient=self.patient,
            medication_name='Paracetamol',
            generic_name='Acetaminophen',
            dosage='500mg',
            frequency='Every 6 hours',
            duration='5 days',
            quantity='20 tablets',
            prescribed_by='Dr. Almaz',
            prescribed_date=date.today(),
            status='active',
            refills_remaining=3
        )

    def test_prescription_fields(self):
        """Test prescription model attributes"""
        self.assertEqual(self.prescription.medication_name, 'Paracetamol')
        self.assertEqual(self.prescription.refills_remaining, 3)
        self.assertEqual(self.prescription.status, 'active')

    def test_prescription_listing_api(self):
        """Test fetching active prescriptions list via API"""
        self.client.force_authenticate(user=self.patient_user)
        response = self.client.get('/api/healthcare/prescriptions/')
        self.assertIn(response.status_code, [200, 201])
        data = response.data.get('results', response.data)
        self.assertTrue(len(data) >= 1)
