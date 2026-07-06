from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from users.models import UserRole, EmergencyAccessLog
from healthcare.models import Patient, HealthcareFacility, EmergencyPlan

User = get_user_model()

class EmergencyAccessTest(TestCase):
    """Unit test suite for Emergency Access requests and verification"""

    def setUp(self):
        self.client = APIClient()
        
        # Doctor User
        self.doctor_user = User.objects.create_user(
            username='emergency_dr',
            email='er_dr@hospital.gov.et',
            password='Password123!',
            first_name='ER',
            last_name='Doctor'
        )
        UserRole.objects.create(user=self.doctor_user, role=User.Role.DOCTOR, is_primary=True)

        # Patient User
        self.patient_user = User.objects.create_user(
            username='er_patient',
            email='patient@emedid.et',
            password='Password123!',
            first_name='ER',
            last_name='Patient',
            fayda_id='FAYDA-ER-999',
            fayda_verified=True
        )
        UserRole.objects.create(user=self.patient_user, role=User.Role.PATIENT, is_primary=True)
        self.patient = Patient.objects.create(user=self.patient_user, blood_type='O+')
        self.emergency_plan = EmergencyPlan.objects.create(patient=self.patient, blood_type='O+')

        self.facility = HealthcareFacility.objects.create(
            facility_id='FAC-ER-01',
            name='Emergency Trauma Center',
            facility_type=HealthcareFacility.FacilityType.HOSPITAL,
            registration_status=HealthcareFacility.RegistrationStatus.ACTIVE,
            address='Addis Ababa',
            city='Addis Ababa',
            region='Addis Ababa',
            phone_number='+251111111111',
            administrator_name='Admin',
            administrator_contact='+251900000000',
            administrator_email='er@hospital.gov.et'
        )

    def test_create_emergency_access_record(self):
        """Test creating an EmergencyAccessLog record"""
        access = EmergencyAccessLog.objects.create(
            patient=self.patient_user,
            accessed_by=self.doctor_user,
            facility=self.facility,
            emergency_type=EmergencyAccessLog.EmergencyType.TRAUMA,
            emergency_description='Unconscious patient in ER',
            clinical_justification='Life threatening trauma',
            ip_address='127.0.0.1',
            user_agent='TestAgent'
        )
        self.assertIsNotNone(access)
        self.assertEqual(access.patient, self.patient_user)
        self.assertEqual(access.emergency_type, 'trauma')

    def test_emergency_access_listing_api(self):
        """Test listing emergency access logs via API"""
        EmergencyAccessLog.objects.create(
            patient=self.patient_user,
            accessed_by=self.doctor_user,
            facility=self.facility,
            emergency_type=EmergencyAccessLog.EmergencyType.MEDICAL_EMERGENCY,
            emergency_description='Severe asthma attack',
            clinical_justification='Emergency treatment',
            ip_address='127.0.0.1',
            user_agent='TestAgent'
        )
        self.client.force_authenticate(user=self.doctor_user)
        response = self.client.get(f'/api/healthcare/emergency-access/{self.patient.id}/')
        self.assertIn(response.status_code, [200, 201])
