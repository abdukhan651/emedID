from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from healthcare.models import Patient, Prescription
from users.models import UserRole

User = get_user_model()


class PrescriptionExistingBehaviorRegressionTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.patient_user = self._user('existing_rx_patient', User.Role.PATIENT)
        self.other_patient_user = self._user('existing_rx_other_patient', User.Role.PATIENT)
        self.doctor_user = self._user('existing_rx_doctor', User.Role.DOCTOR)
        self.patient = Patient.objects.create(user=self.patient_user, blood_type='O-')
        self.other_patient = Patient.objects.create(user=self.other_patient_user, blood_type='A+')
        self.prescription = self._prescription(
            patient=self.patient,
            medication_name='Paracetamol',
            refills_remaining=2,
        )
        self.other_prescription = self._prescription(
            patient=self.other_patient,
            medication_name='Ibuprofen',
            refills_remaining=1,
        )

    def _user(self, username, role):
        user = User.objects.create_user(
            username=username,
            email=f'{username}@example.com',
            password='Password123!',
            first_name=username,
            last_name='User',
        )
        UserRole.objects.create(user=user, role=role, is_primary=True)
        return user

    def _prescription(self, patient, **overrides):
        defaults = {
            'patient': patient,
            'medication_name': 'Default Medicine',
            'generic_name': 'Default Generic',
            'dosage': '500mg',
            'frequency': 'Twice daily',
            'duration': '7 days',
            'quantity': '14 tablets',
            'prescribed_by': 'Dr. Existing',
            'prescribed_date': date(2021, 3, 15),
            'expiry_date': date.today() + timedelta(days=30),
            'status': 'active',
            'refills_remaining': 1,
        }
        defaults.update(overrides)
        return Prescription.objects.create(**defaults)

    def test_patient_prescription_list_contains_own_prescription(self):
        self.client.force_authenticate(user=self.patient_user)

        response = self.client.get('/api/healthcare/prescriptions/')

        self.assertEqual(response.status_code, 200)
        rows = response.data.get('results', response.data)
        medication_names = {row['medication_name'] for row in rows}
        self.assertIn('Paracetamol', medication_names)

    def test_patient_prescription_list_excludes_other_patients(self):
        self.client.force_authenticate(user=self.patient_user)

        response = self.client.get('/api/healthcare/prescriptions/')

        self.assertEqual(response.status_code, 200)
        rows = response.data.get('results', response.data)
        medication_names = {row['medication_name'] for row in rows}
        self.assertNotIn('Ibuprofen', medication_names)

    def test_doctor_prescription_list_can_include_all_patients(self):
        self.client.force_authenticate(user=self.doctor_user)

        response = self.client.get('/api/healthcare/prescriptions/')

        self.assertEqual(response.status_code, 200)
        rows = response.data.get('results', response.data)
        medication_names = {row['medication_name'] for row in rows}
        self.assertIn('Paracetamol', medication_names)
        self.assertIn('Ibuprofen', medication_names)

    def test_refill_request_decrements_existing_refill_counter(self):
        self.client.force_authenticate(user=self.patient_user)

        response = self.client.post(f'/api/healthcare/prescriptions/{self.prescription.id}/refill_request/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['message'], 'Refill request submitted successfully')
        self.prescription.refresh_from_db()
        self.assertEqual(self.prescription.refills_remaining, 1)

    def test_refill_request_rejects_prescription_without_refills(self):
        empty = self._prescription(
            patient=self.patient,
            medication_name='No Refill Medicine',
            refills_remaining=0,
        )
        self.client.force_authenticate(user=self.patient_user)

        response = self.client.post(f'/api/healthcare/prescriptions/{empty.id}/refill_request/')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['error'], 'No refills remaining')

    def test_prescription_detail_exposes_existing_core_fields(self):
        self.client.force_authenticate(user=self.patient_user)

        response = self.client.get(f'/api/healthcare/prescriptions/{self.prescription.id}/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['medication_name'], 'Paracetamol')
        self.assertEqual(response.data['dosage'], '500mg')
        self.assertEqual(response.data['frequency'], 'Twice daily')
        self.assertEqual(response.data['status'], 'active')
