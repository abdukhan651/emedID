from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from healthcare.models import HealthcareFacility, Patient, Prescription
from users.models import UserRole

User = get_user_model()


class PrescriptionDispenseAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.facility = HealthcareFacility.objects.create(
            facility_id='PHARM-API-001',
            name='Tikur Anbessa Pharmacy',
            facility_type=HealthcareFacility.FacilityType.PHARMACY,
            registration_status=HealthcareFacility.RegistrationStatus.ACTIVE,
            address='King George VI Street',
            city='Addis Ababa',
            region='Addis Ababa',
            phone_number='+251911000001',
            administrator_name='Pharmacy Admin',
            administrator_contact='+251911000002',
            administrator_email='admin@tikur.example',
            has_pharmacy_services=True,
        )
        self.other_facility = HealthcareFacility.objects.create(
            facility_id='PHARM-API-002',
            name='St Paul Pharmacy',
            facility_type=HealthcareFacility.FacilityType.PHARMACY,
            registration_status=HealthcareFacility.RegistrationStatus.ACTIVE,
            address='Swaziland Street',
            city='Addis Ababa',
            region='Addis Ababa',
            phone_number='+251911000003',
            administrator_name='Second Admin',
            administrator_contact='+251911000004',
            administrator_email='admin@stpaul.example',
            has_pharmacy_services=True,
        )
        self.patient_user = self._user('api_patient', User.Role.PATIENT)
        self.other_patient_user = self._user('api_other_patient', User.Role.PATIENT)
        self.pharmacist = self._user('api_pharmacist', User.Role.PHARMACIST)
        self.admin = self._user('api_admin', User.Role.ADMIN)
        self.doctor = self._user('api_doctor', User.Role.DOCTOR)
        self.patient = Patient.objects.create(user=self.patient_user, blood_type='A+')
        self.other_patient = Patient.objects.create(user=self.other_patient_user, blood_type='B+')
        self.prescription = self._prescription(self.patient, refills_remaining=2)

    def _user(self, username, role):
        user = User.objects.create_user(
            username=username,
            email=f'{username}@example.com',
            password='Password123!',
            first_name=username,
            last_name='User',
        )
        UserRole.objects.create(user=user, role=role, is_primary=True, is_verified=True)
        return user

    def _prescription(self, patient, **overrides):
        defaults = {
            'patient': patient,
            'medication_name': 'Amoxicillin',
            'generic_name': 'Amoxicillin',
            'dosage': '500mg',
            'frequency': 'Twice daily',
            'duration': '7 days',
            'quantity': '14 capsules',
            'prescribed_by': 'Dr. Senait',
            'prescribed_date': date(2021, 3, 15),
            'expiry_date': date.today() + timedelta(days=30),
            'status': 'active',
            'refills_remaining': 2,
        }
        defaults.update(overrides)
        return Prescription.objects.create(**defaults)

    def _payload(self, **overrides):
        payload = {
            'facility': self.facility.id,
            'quantity_dispensed': 14,
            'dispensed_by_name': 'Aster Bekele',
            'batch_number': 'BATCH-API-001',
            'notes': 'Monthly refill',
        }
        payload.update(overrides)
        return payload

    def _dispense_url(self, prescription=None):
        prescription = prescription or self.prescription
        return f'/api/healthcare/prescriptions/{prescription.id}/dispense/'

    def test_pharmacist_can_dispense_active_prescription(self):
        self.client.force_authenticate(user=self.pharmacist)

        response = self.client.post(self._dispense_url(), self._payload(), format='json')

        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data['success'])
        prescription_data = response.data['data']['prescription']
        dispense_data = response.data['data']['dispense']
        self.assertEqual(prescription_data['id'], str(self.prescription.id))
        self.assertEqual(prescription_data['status'], 'active')
        self.assertEqual(prescription_data['refills_remaining'], 1)
        self.assertEqual(prescription_data['dispense_count'], 1)
        self.assertIsNotNone(prescription_data['last_dispensed_at'])
        self.assertEqual(dispense_data['prescription'], str(self.prescription.id))
        self.assertEqual(dispense_data['facility'], self.facility.id)
        self.assertEqual(dispense_data['facility_name'], 'Tikur Anbessa Pharmacy')
        self.assertEqual(dispense_data['quantity_dispensed'], 14)
        self.assertEqual(dispense_data['dispensed_by'], self.pharmacist.id)
        self.assertEqual(dispense_data['dispensed_by_name'], 'Aster Bekele')
        self.assertEqual(dispense_data['batch_number'], 'BATCH-API-001')
        self.assertEqual(dispense_data['notes'], 'Monthly refill')
        self.assertIsNotNone(dispense_data['id'])
        self.assertIsNotNone(dispense_data['dispensed_at'])
        self.prescription.refresh_from_db()
        self.assertEqual(self.prescription.refills_remaining, 1)

    def test_notes_are_optional_and_default_to_an_empty_string(self):
        self.client.force_authenticate(user=self.pharmacist)
        payload = self._payload()
        payload.pop('notes')

        response = self.client.post(self._dispense_url(), payload, format='json')

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['data']['dispense']['notes'], '')
        self.prescription.refresh_from_db()
        self.assertEqual(self.prescription.refills_remaining, 1)

    def test_admin_can_dispense_active_prescription(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self._dispense_url(),
            self._payload(batch_number='BATCH-ADMIN-001'),
            format='json',
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['data']['dispense']['dispensed_by'], self.admin.id)

    def test_doctor_cannot_dispense_prescription(self):
        self.client.force_authenticate(user=self.doctor)

        response = self.client.post(self._dispense_url(), self._payload(), format='json')

        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            response.data,
            {
                'success': False,
                'error': 'Only pharmacists and administrators can dispense prescriptions.',
            },
        )

    def test_patient_cannot_dispense_prescription(self):
        self.client.force_authenticate(user=self.patient_user)

        response = self.client.post(self._dispense_url(), self._payload(), format='json')

        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            response.data['error'],
            'Only pharmacists and administrators can dispense prescriptions.',
        )

    def test_unauthenticated_dispense_returns_401(self):
        response = self.client.post(self._dispense_url(), self._payload(), format='json')

        self.assertEqual(response.status_code, 401)

    def test_missing_required_fields_return_400(self):
        self.client.force_authenticate(user=self.pharmacist)

        response = self.client.post(self._dispense_url(), {}, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('facility', response.data)
        self.assertIn('quantity_dispensed', response.data)
        self.assertIn('dispensed_by_name', response.data)
        self.assertIn('batch_number', response.data)

    def test_non_positive_quantity_returns_400(self):
        self.client.force_authenticate(user=self.pharmacist)

        response = self.client.post(
            self._dispense_url(),
            self._payload(quantity_dispensed=0),
            format='json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('quantity_dispensed', response.data)

    def test_unknown_facility_returns_400(self):
        self.client.force_authenticate(user=self.pharmacist)

        response = self.client.post(
            self._dispense_url(),
            self._payload(facility=999999),
            format='json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('facility', response.data)

    def test_expired_prescription_returns_400(self):
        expired = self._prescription(
            self.patient,
            medication_name='Expired Amoxicillin',
            expiry_date=date.today() - timedelta(days=1),
        )
        self.client.force_authenticate(user=self.pharmacist)

        response = self.client.post(self._dispense_url(expired), self._payload(), format='json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['error'], 'Expired prescriptions cannot be dispensed.')

    def test_completed_prescription_returns_400(self):
        completed = self._prescription(
            self.patient,
            medication_name='Completed Amoxicillin',
            status='completed',
        )
        self.client.force_authenticate(user=self.pharmacist)

        response = self.client.post(self._dispense_url(completed), self._payload(), format='json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['error'], 'Only active prescriptions can be dispensed.')

    def test_exhausted_prescription_returns_400(self):
        exhausted = self._prescription(
            self.patient,
            medication_name='Exhausted Amoxicillin',
            refills_remaining=0,
        )
        self.client.force_authenticate(user=self.pharmacist)

        response = self.client.post(self._dispense_url(exhausted), self._payload(), format='json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['error'], 'No refills remaining for this prescription.')

    def test_duplicate_prescription_facility_batch_returns_409(self):
        self.client.force_authenticate(user=self.pharmacist)
        first = self.client.post(self._dispense_url(), self._payload(), format='json')

        second = self.client.post(self._dispense_url(), self._payload(), format='json')

        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 409)
        self.assertEqual(
            second.data['error'],
            'This prescription batch has already been dispensed at this facility.',
        )
        self.prescription.refresh_from_db()
        self.assertEqual(self.prescription.refills_remaining, 1)

    def test_same_batch_at_different_facility_is_allowed(self):
        self.client.force_authenticate(user=self.pharmacist)
        first = self.client.post(self._dispense_url(), self._payload(), format='json')

        second = self.client.post(
            self._dispense_url(),
            self._payload(facility=self.other_facility.id),
            format='json',
        )

        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 201)
        self.prescription.refresh_from_db()
        self.assertEqual(self.prescription.refills_remaining, 0)

    def test_final_refill_succeeds_and_next_attempt_fails(self):
        prescription = self._prescription(self.patient, medication_name='Last Refill', refills_remaining=1)
        self.client.force_authenticate(user=self.pharmacist)

        final_response = self.client.post(
            self._dispense_url(prescription),
            self._payload(batch_number='BATCH-FINAL-001'),
            format='json',
        )
        exhausted_response = self.client.post(
            self._dispense_url(prescription),
            self._payload(batch_number='BATCH-FINAL-002'),
            format='json',
        )

        self.assertEqual(final_response.status_code, 201)
        self.assertEqual(final_response.data['data']['prescription']['refills_remaining'], 0)
        self.assertEqual(exhausted_response.status_code, 400)
        self.assertEqual(exhausted_response.data['error'], 'No refills remaining for this prescription.')
        prescription.refresh_from_db()

    def test_prescription_detail_includes_dispense_summary_and_history(self):
        self.client.force_authenticate(user=self.pharmacist)
        self.client.post(
            self._dispense_url(),
            self._payload(batch_number='BATCH-OLDER-001'),
            format='json',
        )
        self.client.post(
            self._dispense_url(),
            self._payload(batch_number='BATCH-NEWER-001'),
            format='json',
        )

        response = self.client.get(f'/api/healthcare/prescriptions/{self.prescription.id}/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['dispense_count'], 2)
        self.assertIsNotNone(response.data['last_dispensed_at'])
        self.assertEqual(len(response.data['dispense_history']), 2)
        self.assertEqual(response.data['dispense_history'][0]['batch_number'], 'BATCH-NEWER-001')
        self.assertEqual(response.data['dispense_history'][1]['batch_number'], 'BATCH-OLDER-001')

    def test_patient_dispense_history_returns_only_own_events(self):
        other_prescription = self._prescription(
            self.other_patient,
            medication_name='Other Patient Medication',
        )
        self.client.force_authenticate(user=self.pharmacist)
        self.client.post(
            self._dispense_url(self.prescription),
            self._payload(batch_number='BATCH-PATIENT-001'),
            format='json',
        )
        self.client.post(
            self._dispense_url(other_prescription),
            self._payload(batch_number='BATCH-OTHER-001'),
            format='json',
        )

        self.client.force_authenticate(user=self.patient_user)
        response = self.client.get('/api/healthcare/prescriptions/dispense-history/')

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['data'][0]['prescription'], str(self.prescription.id))
        self.assertEqual(response.data['data'][0]['medication_name'], 'Amoxicillin')
        self.assertEqual(response.data['data'][0]['batch_number'], 'BATCH-PATIENT-001')

    def test_patient_dispense_history_is_ordered_newest_first(self):
        self.client.force_authenticate(user=self.pharmacist)
        self.client.post(
            self._dispense_url(),
            self._payload(batch_number='BATCH-HISTORY-OLDER-001'),
            format='json',
        )
        self.client.post(
            self._dispense_url(),
            self._payload(batch_number='BATCH-HISTORY-NEWER-001'),
            format='json',
        )
        self.client.force_authenticate(user=self.patient_user)

        response = self.client.get('/api/healthcare/prescriptions/dispense-history/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 2)
        self.assertEqual(response.data['data'][0]['batch_number'], 'BATCH-HISTORY-NEWER-001')
        self.assertEqual(response.data['data'][1]['batch_number'], 'BATCH-HISTORY-OLDER-001')
    def test_pharmacist_can_filter_dispense_history_by_patient_id(self):
        other_prescription = self._prescription(
            self.other_patient,
            medication_name='Pharmacist History Filter',
            refills_remaining=1,
        )
        self.client.force_authenticate(user=self.pharmacist)
        self.client.post(
            self._dispense_url(other_prescription),
            self._payload(batch_number='BATCH-PHARMACIST-HISTORY-001'),
            format='json',
        )

        response = self.client.get(
            f'/api/healthcare/prescriptions/dispense-history/?patient_id={self.other_patient.id}'
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['data'][0]['prescription'], str(other_prescription.id))

    def test_admin_can_filter_dispense_history_by_patient_id(self):
        other_prescription = self._prescription(
            self.other_patient,
            medication_name='Other Patient Medication',
        )
        self.client.force_authenticate(user=self.pharmacist)
        self.client.post(
            self._dispense_url(self.prescription),
            self._payload(batch_number='BATCH-HISTORY-001'),
            format='json',
        )
        self.client.post(
            self._dispense_url(other_prescription),
            self._payload(batch_number='BATCH-HISTORY-002'),
            format='json',
        )

        self.client.force_authenticate(user=self.admin)
        response = self.client.get(
            f'/api/healthcare/prescriptions/dispense-history/?patient_id={self.other_patient.id}'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['data'][0]['prescription'], str(other_prescription.id))

    def test_pharmacist_can_view_dispense_summary(self):
        self.client.force_authenticate(user=self.pharmacist)
        self.client.post(
            self._dispense_url(),
            self._payload(batch_number='BATCH-SUMMARY-001', quantity_dispensed=14),
            format='json',
        )
        self.client.post(
            self._dispense_url(),
            self._payload(batch_number='BATCH-SUMMARY-002', quantity_dispensed=7),
            format='json',
        )

        response = self.client.get('/api/healthcare/prescriptions/dispense-summary/')

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['success'])
        data = response.data['data']
        self.assertEqual(data['total_dispenses'], 2)
        self.assertEqual(data['total_quantity_dispensed'], 21)
        self.assertEqual(data['unique_prescriptions_dispensed'], 1)
        self.assertEqual(data['unique_patients_served'], 1)
        self.assertEqual(len(data['recent_batches']), 2)
        self.assertEqual(data['recent_batches'][0]['batch_number'], 'BATCH-SUMMARY-002')
        self.assertEqual(data['recent_batches'][1]['batch_number'], 'BATCH-SUMMARY-001')
        self.assertEqual(data['low_refill_prescriptions'][0]['id'], str(self.prescription.id))
        self.assertEqual(data['low_refill_prescriptions'][0]['refills_remaining'], 0)

    def test_admin_can_filter_dispense_summary_by_facility(self):
        self.client.force_authenticate(user=self.pharmacist)
        self.client.post(
            self._dispense_url(),
            self._payload(batch_number='BATCH-FACILITY-001', quantity_dispensed=10),
            format='json',
        )
        self.client.post(
            self._dispense_url(),
            self._payload(
                facility=self.other_facility.id,
                batch_number='BATCH-FACILITY-002',
                quantity_dispensed=5,
            ),
            format='json',
        )

        self.client.force_authenticate(user=self.admin)
        response = self.client.get(
            f'/api/healthcare/prescriptions/dispense-summary/?facility_id={self.other_facility.id}'
        )

        self.assertEqual(response.status_code, 200)
        data = response.data['data']
        self.assertEqual(data['total_dispenses'], 1)
        self.assertEqual(data['total_quantity_dispensed'], 5)
        self.assertEqual(data['recent_batches'][0]['facility'], self.other_facility.id)
        self.assertEqual(data['recent_batches'][0]['facility_name'], 'St Paul Pharmacy')

    def test_admin_can_filter_dispense_summary_by_patient(self):
        other_prescription = self._prescription(
            self.other_patient,
            medication_name='Other Patient Summary Medication',
        )
        self.client.force_authenticate(user=self.pharmacist)
        self.client.post(
            self._dispense_url(self.prescription),
            self._payload(batch_number='BATCH-SUMMARY-PATIENT-001', quantity_dispensed=11),
            format='json',
        )
        self.client.post(
            self._dispense_url(other_prescription),
            self._payload(batch_number='BATCH-SUMMARY-PATIENT-002', quantity_dispensed=9),
            format='json',
        )

        self.client.force_authenticate(user=self.admin)
        response = self.client.get(
            f'/api/healthcare/prescriptions/dispense-summary/?patient_id={self.other_patient.id}'
        )

        self.assertEqual(response.status_code, 200)
        data = response.data['data']
        self.assertEqual(data['total_dispenses'], 1)
        self.assertEqual(data['total_quantity_dispensed'], 9)
        self.assertEqual(data['unique_patients_served'], 1)
        self.assertEqual(data['low_refill_prescriptions'][0]['id'], str(other_prescription.id))

    def test_summary_limits_recent_batches_to_five_newest_events(self):
        prescription = self._prescription(
            self.patient,
            medication_name='Recent Batch Limit',
            refills_remaining=6,
        )
        self.client.force_authenticate(user=self.pharmacist)

        for number in range(6):
            response = self.client.post(
                self._dispense_url(prescription),
                self._payload(batch_number=f'BATCH-LIMIT-{number:03d}'),
                format='json',
            )
            self.assertEqual(response.status_code, 201)

        response = self.client.get('/api/healthcare/prescriptions/dispense-summary/')
        recent_batches = response.data['data']['recent_batches']

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(recent_batches), 5)
        self.assertEqual(recent_batches[0]['batch_number'], 'BATCH-LIMIT-005')
        self.assertEqual(recent_batches[-1]['batch_number'], 'BATCH-LIMIT-001')
    def test_doctor_cannot_view_dispense_summary_endpoint(self):
        self.client.force_authenticate(user=self.doctor)

        response = self.client.get('/api/healthcare/prescriptions/dispense-summary/')

        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            response.data,
            {
                'success': False,
                'error': 'Only pharmacists and administrators can view dispense summaries.',
            },
        )

    def test_invalid_summary_filters_return_400(self):
        self.client.force_authenticate(user=self.admin)

        bad_facility = self.client.get('/api/healthcare/prescriptions/dispense-summary/?facility_id=999999')
        bad_patient = self.client.get('/api/healthcare/prescriptions/dispense-summary/?patient_id=999999')

        self.assertEqual(bad_facility.status_code, 400)
        self.assertIn('facility_id', bad_facility.data)
        self.assertEqual(bad_patient.status_code, 400)
        self.assertIn('patient_id', bad_patient.data)
    def test_doctor_cannot_view_dispense_history_endpoint(self):
        self.client.force_authenticate(user=self.doctor)

        response = self.client.get('/api/healthcare/prescriptions/dispense-history/')

        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            response.data,
            {
                'success': False,
                'error': 'Only patients, pharmacists, and administrators can view dispense history.',
            },
        )
