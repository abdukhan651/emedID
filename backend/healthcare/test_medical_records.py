from datetime import date
from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from users.models import UserRole
from healthcare.models import Patient, HealthcareFacility, MedicalRecord

User = get_user_model()

class MedicalRecordAPITest(TestCase):
    """Unit test suite for MedicalRecord model and retrieval API endpoints"""

    def setUp(self):
        self.client = APIClient()
        self.doctor_user = User.objects.create_user(
            username='rec_doctor',
            email='rec_dr@example.com',
            password='Password123!',
            first_name='Record',
            last_name='Doctor'
        )
        UserRole.objects.create(user=self.doctor_user, role=User.Role.DOCTOR, is_primary=True)

        self.patient_user = User.objects.create_user(
            username='rec_patient',
            email='rec_patient@example.com',
            password='Password123!',
            first_name='Record',
            last_name='Patient'
        )
        UserRole.objects.create(user=self.patient_user, role=User.Role.PATIENT, is_primary=True)
        self.patient = Patient.objects.create(user=self.patient_user, blood_type='O+')

        self.facility = HealthcareFacility.objects.create(
            facility_id='FAC-REC-01',
            name='St. Paul Referral Hospital',
            facility_type=HealthcareFacility.FacilityType.HOSPITAL,
            registration_status=HealthcareFacility.RegistrationStatus.ACTIVE,
            address='Gullele',
            city='Addis Ababa',
            region='Addis Ababa',
            phone_number='+251112223344',
            administrator_name='Dr. Solomon',
            administrator_contact='+251911000222',
            administrator_email='admin@stpaul.gov.et'
        )

        self.medical_record = MedicalRecord.objects.create(
            patient=self.patient,
            provider_name='Dr. Record Doctor',
            originating_facility=self.facility,
            record_type='consultation',
            title='Cardiology Consultation',
            description='Chest discomfort during exertion',
            diagnosis='Mild angina pectoris',
            treatment='Prescribed Nitroglycerin as needed',
            symptoms=['Chest tightness', 'Shortness of breath'],
            visit_date=date.today()
        )

    def test_medical_record_fields(self):
        """Test MedicalRecord attributes and values"""
        self.assertEqual(self.medical_record.record_type, 'consultation')
        self.assertEqual(self.medical_record.diagnosis, 'Mild angina pectoris')

    def test_medical_records_list_api(self):
        """Test fetching medical records list via API"""
        self.client.force_authenticate(user=self.patient_user)
        response = self.client.get('/api/healthcare/medical-records/')
        self.assertIn(response.status_code, [200, 201])
        data = response.data.get('results', response.data)
        self.assertTrue(len(data) >= 1)
