from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from healthcare.models import HealthcareFacility, Patient, Prescription
from healthcare.services import PrescriptionDispenseService
from users.models import UserRole

User = get_user_model()


class PrescriptionDispenseServiceTest(TestCase):
    def setUp(self):
        self.facility = HealthcareFacility.objects.create(
            facility_id='PHARM-SVC-001',
            name='Zewditu Pharmacy',
            facility_type=HealthcareFacility.FacilityType.PHARMACY,
            registration_status=HealthcareFacility.RegistrationStatus.ACTIVE,
            address='Ras Desta Damtew Street',
            city='Addis Ababa',
            region='Addis Ababa',
            phone_number='+251922000001',
            administrator_name='Service Admin',
            administrator_contact='+251922000002',
            administrator_email='service-admin@example.com',
            has_pharmacy_services=True,
        )
        self.actor = User.objects.create_user(
            username='svc_pharmacist',
            email='svc_pharmacist@example.com',
            password='Password123!',
            first_name='Service',
            last_name='Pharmacist',
        )
        UserRole.objects.create(user=self.actor, role=User.Role.PHARMACIST, is_primary=True)
        self.patient_user = User.objects.create_user(
            username='svc_patient',
            email='svc_patient@example.com',
            password='Password123!',
            first_name='Service',
            last_name='Patient',
        )
        UserRole.objects.create(user=self.patient_user, role=User.Role.PATIENT, is_primary=True)
        self.patient = Patient.objects.create(user=self.patient_user, blood_type='O+')
        self.prescription = self._prescription(refills_remaining=2)

    def _prescription(self, **overrides):
        defaults = {
            'patient': self.patient,
            'medication_name': 'Metformin',
            'generic_name': 'Metformin',
            'dosage': '500mg',
            'frequency': 'Once daily',
            'duration': '30 days',
            'quantity': '30 tablets',
            'prescribed_by': 'Dr. Alem',
            'prescribed_date': date(2021, 3, 15),
            'expiry_date': date.today() + timedelta(days=45),
            'status': 'active',
            'refills_remaining': 2,
        }
        defaults.update(overrides)
        return Prescription.objects.create(**defaults)

    def _dispense(self, prescription=None, **overrides):
        kwargs = {
            'facility': self.facility,
            'quantity_dispensed': 30,
            'dispensed_by_name': 'Mekdes Tadesse',
            'batch_number': 'BATCH-SVC-001',
            'notes': 'Service dispense',
            'actor': self.actor,
        }
        kwargs.update(overrides)
        return PrescriptionDispenseService.dispense_prescription(
            prescription or self.prescription,
            **kwargs,
        )

    def test_dispense_prescription_returns_contract_shape(self):
        result = self._dispense()

        self.assertEqual(set(result.keys()), {'prescription', 'dispense', 'refills_remaining', 'dispense_count'})
        self.assertEqual(result['prescription'].id, self.prescription.id)
        self.assertEqual(result['dispense'].prescription_id, self.prescription.id)
        self.assertEqual(result['dispense'].facility_id, self.facility.id)
        self.assertEqual(result['dispense'].dispensed_by_id, self.actor.id)
        self.assertEqual(result['dispense'].dispensed_by_name, 'Mekdes Tadesse')
        self.assertEqual(result['dispense'].batch_number, 'BATCH-SVC-001')
        self.assertEqual(result['dispense'].quantity_dispensed, 30)
        self.assertEqual(result['refills_remaining'], 1)
        self.assertEqual(result['dispense_count'], 1)

    def test_successful_dispense_decrements_refills_once(self):
        self._dispense()

        self.prescription.refresh_from_db()
        self.assertEqual(self.prescription.refills_remaining, 1)
        self.assertEqual(PrescriptionDispenseService.get_dispense_summary()['total_dispenses'], 1)

    def test_final_refill_is_allowed(self):
        prescription = self._prescription(medication_name='Final Metformin', refills_remaining=1)

        result = self._dispense(prescription, batch_number='BATCH-FINAL-SVC')

        prescription.refresh_from_db()
        self.assertEqual(result['refills_remaining'], 0)
        self.assertEqual(prescription.refills_remaining, 0)
        self.assertEqual(PrescriptionDispenseService.get_dispense_summary()['total_dispenses'], 1)

    def test_exhausted_prescription_raises_validation_error(self):
        prescription = self._prescription(medication_name='No Refill Metformin', refills_remaining=0)

        with self.assertRaisesMessage(ValidationError, 'No refills remaining for this prescription.'):
            self._dispense(prescription, batch_number='BATCH-EXHAUSTED')

        self.assertEqual(PrescriptionDispenseService.get_dispense_summary()['total_dispenses'], 0)

    def test_inactive_prescription_raises_validation_error(self):
        prescription = self._prescription(medication_name='Stopped Metformin', status='discontinued')

        with self.assertRaisesMessage(ValidationError, 'Only active prescriptions can be dispensed.'):
            self._dispense(prescription, batch_number='BATCH-INACTIVE')

    def test_expired_prescription_raises_validation_error(self):
        prescription = self._prescription(
            medication_name='Expired Metformin',
            expiry_date=date.today() - timedelta(days=1),
        )

        with self.assertRaisesMessage(ValidationError, 'Expired prescriptions cannot be dispensed.'):
            self._dispense(prescription, batch_number='BATCH-EXPIRED')

    def test_non_positive_quantity_raises_validation_error(self):
        with self.assertRaisesMessage(ValidationError, 'Quantity dispensed must be a positive integer.'):
            self._dispense(quantity_dispensed=0)

        self.prescription.refresh_from_db()
        self.assertEqual(self.prescription.refills_remaining, 2)
        self.assertEqual(PrescriptionDispenseService.get_dispense_summary()['total_dispenses'], 0)

    def test_blank_dispensed_by_name_raises_validation_error(self):
        with self.assertRaisesMessage(ValidationError, 'Dispensed by name is required.'):
            self._dispense(dispensed_by_name='   ')

    def test_blank_batch_number_raises_validation_error(self):
        with self.assertRaisesMessage(ValidationError, 'Batch number is required.'):
            self._dispense(batch_number='   ')

    def test_duplicate_prescription_facility_batch_raises_duplicate_error(self):
        self._dispense()

        with self.assertRaisesMessage(
            PrescriptionDispenseService.DuplicateDispenseError,
            'This prescription batch has already been dispensed at this facility.',
        ):
            self._dispense()

        self.prescription.refresh_from_db()
        self.assertEqual(self.prescription.refills_remaining, 1)
        self.assertEqual(PrescriptionDispenseService.get_dispense_summary()['total_dispenses'], 1)

    def test_dispense_summary_counts_events_quantity_prescriptions_and_patients(self):
        other_user = User.objects.create_user(
            username='svc_summary_other_patient',
            email='svc_summary_other_patient@example.com',
            password='Password123!',
            first_name='Summary',
            last_name='Other',
        )
        UserRole.objects.create(user=other_user, role=User.Role.PATIENT, is_primary=True)
        other_patient = Patient.objects.create(user=other_user, blood_type='AB+')
        other_prescription = Prescription.objects.create(
            patient=other_patient,
            medication_name='Atorvastatin',
            generic_name='Atorvastatin',
            dosage='20mg',
            frequency='Nightly',
            duration='30 days',
            quantity='30 tablets',
            prescribed_by='Dr. Alem',
            prescribed_date=date(2021, 3, 15),
            expiry_date=date.today() + timedelta(days=45),
            status='active',
            refills_remaining=1,
        )
        self._dispense(batch_number='BATCH-SUMMARY-SVC-001', quantity_dispensed=30)
        self._dispense(
            other_prescription,
            batch_number='BATCH-SUMMARY-SVC-002',
            quantity_dispensed=15,
        )

        summary = PrescriptionDispenseService.get_dispense_summary()

        self.assertEqual(summary['total_dispenses'], 2)
        self.assertEqual(summary['total_quantity_dispensed'], 45)
        self.assertEqual(summary['unique_prescriptions_dispensed'], 2)
        self.assertEqual(summary['unique_patients_served'], 2)
        self.assertEqual(len(summary['recent_batches']), 2)
        self.assertEqual(summary['recent_batches'][0]['batch_number'], 'BATCH-SUMMARY-SVC-002')
        self.assertEqual(summary['recent_batches'][1]['batch_number'], 'BATCH-SUMMARY-SVC-001')
        self.assertEqual(set(summary['recent_batches'][0]), {
            'batch_number', 'facility', 'facility_name', 'dispensed_at',
        })
        self.assertEqual(set(summary['low_refill_prescriptions'][0]), {
            'id', 'patient', 'patient_name', 'medication_name',
            'refills_remaining', 'status',
        })

    def test_dispense_summary_filters_by_facility(self):
        other_facility = HealthcareFacility.objects.create(
            facility_id='PHARM-SVC-002',
            name='Alert Pharmacy',
            facility_type=HealthcareFacility.FacilityType.PHARMACY,
            registration_status=HealthcareFacility.RegistrationStatus.ACTIVE,
            address='Churchill Avenue',
            city='Addis Ababa',
            region='Addis Ababa',
            phone_number='+251933000001',
            administrator_name='Alert Admin',
            administrator_contact='+251933000002',
            administrator_email='alert-admin@example.com',
            has_pharmacy_services=True,
        )
        self._dispense(batch_number='BATCH-FILTER-SVC-001', quantity_dispensed=30)
        self._dispense(
            batch_number='BATCH-FILTER-SVC-002',
            quantity_dispensed=10,
            facility=other_facility,
        )

        summary = PrescriptionDispenseService.get_dispense_summary(facility=other_facility)

        self.assertEqual(summary['total_dispenses'], 1)
        self.assertEqual(summary['total_quantity_dispensed'], 10)
        self.assertEqual(summary['recent_batches'][0]['facility'], other_facility.id)
        self.assertEqual(summary['recent_batches'][0]['facility_name'], 'Alert Pharmacy')

    def test_dispense_summary_filters_by_patient(self):
        other_user = User.objects.create_user(
            username='svc_filter_other_patient',
            email='svc_filter_other_patient@example.com',
            password='Password123!',
            first_name='Filter',
            last_name='Other',
        )
        UserRole.objects.create(user=other_user, role=User.Role.PATIENT, is_primary=True)
        other_patient = Patient.objects.create(user=other_user, blood_type='A-')
        other_prescription = Prescription.objects.create(
            patient=other_patient,
            medication_name='Losartan',
            generic_name='Losartan',
            dosage='50mg',
            frequency='Daily',
            duration='30 days',
            quantity='30 tablets',
            prescribed_by='Dr. Alem',
            prescribed_date=date(2021, 3, 15),
            expiry_date=date.today() + timedelta(days=45),
            status='active',
            refills_remaining=1,
        )
        self._dispense(batch_number='BATCH-PATIENT-SVC-001', quantity_dispensed=30)
        self._dispense(
            other_prescription,
            batch_number='BATCH-PATIENT-SVC-002',
            quantity_dispensed=20,
        )

        summary = PrescriptionDispenseService.get_dispense_summary(patient=other_patient)

        self.assertEqual(summary['total_dispenses'], 1)
        self.assertEqual(summary['total_quantity_dispensed'], 20)
        self.assertEqual(summary['unique_patients_served'], 1)
        self.assertEqual(summary['low_refill_prescriptions'][0]['id'], str(other_prescription.id))
        self.assertEqual(summary['low_refill_prescriptions'][0]['patient'], other_patient.id)

    def test_empty_dispense_summary_returns_zero_counts(self):
        summary = PrescriptionDispenseService.get_dispense_summary()

        self.assertEqual(summary['total_dispenses'], 0)
        self.assertEqual(summary['total_quantity_dispensed'], 0)
        self.assertEqual(summary['unique_prescriptions_dispensed'], 0)
        self.assertEqual(summary['unique_patients_served'], 0)
        self.assertEqual(summary['low_refill_prescriptions'], [])
        self.assertEqual(summary['recent_batches'], [])
    def test_dispense_count_tracks_multiple_events(self):
        self._dispense(batch_number='BATCH-SVC-COUNT-001')
        second = self._dispense(batch_number='BATCH-SVC-COUNT-002')

        self.assertEqual(second['dispense_count'], 2)
        self.prescription.refresh_from_db()
        self.assertEqual(self.prescription.refills_remaining, 0)
        self.assertEqual(PrescriptionDispenseService.get_dispense_summary()['total_dispenses'], 2)
