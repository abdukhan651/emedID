from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import date, time
from .models import (
    Patient, MedicalRecord, HealthMetric, Appointment, Prescription,
    EmergencyContact, EmergencyPlan, SymptomLog, HealthcareFacility
)

from users.models import UserRole

User = get_user_model()

class HealthcareModelsTest(TestCase):
    """Test healthcare models"""
    
    def setUp(self):
        """Set up test data"""
        # Create test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )
        UserRole.objects.create(user=self.user, role=User.Role.PATIENT, is_primary=True)
        
        # Create test facility
        self.facility = HealthcareFacility.objects.create(
            facility_id='HOSP-001',
            name='City Hospital',
            facility_type='hospital',
            address='123 Main St',
            city='Addis Ababa',
            region='Addis Ababa',
            phone_number='+251911000000',
            administrator_name='Admin',
            administrator_contact='+251911000000',
            administrator_email='admin@hospital.gov.et'
        )
        
        # Create test patient
        self.patient = Patient.objects.create(
            user=self.user,
            blood_type='A+',
            height=170.0,
            weight=70.0,
            allergies=['Penicillin'],
            chronic_conditions=['Hypertension'],
            current_medications=['Lisinopril'],
            emergency_contact_name='John Doe',
            emergency_contact_phone='+251911234567',
            emergency_contact_relationship='Spouse'
        )
    
    def test_patient_creation(self):
        """Test patient model creation"""
        self.assertEqual(self.patient.user.get_full_name(), 'Test User')
        self.assertEqual(self.patient.blood_type, 'A+')
        self.assertEqual(self.patient.allergies, ['Penicillin'])
        self.assertEqual(self.patient.chronic_conditions, ['Hypertension'])
    
    def test_medical_record_creation(self):
        """Test medical record model creation"""
        record = MedicalRecord.objects.create(
            patient=self.patient,
            record_type='consultation',
            title='Annual Checkup',
            description='Routine annual health checkup',
            provider_name='Dr. Smith',
            originating_facility=self.facility,
            diagnosis='Healthy',
            symptoms=[],
            treatment='No treatment needed',
            visit_date=date.today()
        )
        
        self.assertEqual(record.patient, self.patient)
        self.assertEqual(record.record_type, 'consultation')
        self.assertEqual(record.title, 'Annual Checkup')
    
    def test_health_metric_creation(self):
        """Test health metric model creation"""
        metric = HealthMetric.objects.create(
            patient=self.patient,
            metric_type='blood_pressure',
            systolic=120,
            diastolic=80,
            status='normal',
            measured_at=timezone.now(),
            recorded_by=self.user
        )
        
        self.assertEqual(metric.patient, self.patient)
        self.assertEqual(metric.metric_type, 'blood_pressure')
        self.assertEqual(metric.systolic, 120)
        self.assertEqual(metric.diastolic, 80)
    
    def test_appointment_creation(self):
        """Test appointment model creation"""
        appointment = Appointment.objects.create(
            patient=self.patient,
            title='Follow-up Visit',
            description='Follow-up appointment for hypertension',
            appointment_type='follow_up',
            scheduled_date=date.today(),
            scheduled_time=time(10, 0),
            duration=30,
            doctor_name='Dr. Johnson',
            facility_name='City Hospital'
        )
        
        self.assertEqual(appointment.patient, self.patient)
        self.assertEqual(appointment.title, 'Follow-up Visit')
        self.assertEqual(appointment.appointment_type, 'follow_up')
    
    def test_prescription_creation(self):
        """Test prescription model creation"""
        prescription = Prescription.objects.create(
            patient=self.patient,
            medication_name='Lisinopril',
            generic_name='Lisinopril',
            dosage='10mg',
            frequency='Once daily',
            duration='30 days',
            quantity='30 tablets',
            prescribed_by='Dr. Smith',
            prescribed_date=date.today(),
            status='active',
            refills_remaining=2
        )
        
        self.assertEqual(prescription.patient, self.patient)
        self.assertEqual(prescription.medication_name, 'Lisinopril')
        self.assertEqual(prescription.status, 'active')
    
    def test_emergency_contact_creation(self):
        """Test emergency contact model creation"""
        contact = EmergencyContact.objects.create(
            patient=self.patient,
            name='Jane Doe',
            relationship='Daughter',
            phone_number='+251922345678',
            is_primary=True,
            can_access_medical_info=True
        )
        
        self.assertEqual(contact.patient, self.patient)
        self.assertEqual(contact.name, 'Jane Doe')
        self.assertTrue(contact.is_primary)
    
    def test_emergency_plan_creation(self):
        """Test emergency plan model creation"""
        plan = EmergencyPlan.objects.create(
            patient=self.patient,
            blood_type='A+',
            allergies=['Penicillin'],
            chronic_conditions=['Hypertension'],
            current_medications=['Lisinopril'],
            emergency_instructions='Contact emergency contact immediately',
            do_not_resuscitate=False,
            organ_donor=True
        )
        
        self.assertEqual(plan.patient, self.patient)
        self.assertEqual(plan.blood_type, 'A+')
        self.assertFalse(plan.do_not_resuscitate)
        self.assertTrue(plan.organ_donor)
    
    def test_symptom_log_creation(self):
        """Test symptom log model creation"""
        symptom_log = SymptomLog.objects.create(
            patient=self.patient,
            symptoms=['Headache', 'Fatigue'],
            severity=2,
            duration='2 days',
            description='Mild headache with fatigue',
            triggers=['Stress'],
            medications_taken=['Ibuprofen']
        )
        
        self.assertEqual(symptom_log.patient, self.patient)
        self.assertEqual(symptom_log.symptoms, ['Headache', 'Fatigue'])
        self.assertEqual(symptom_log.severity, 2)
    
    # Audit log tests moved to users app to avoid conflicts

class HealthcareAPITest(TestCase):
    """Test healthcare API endpoints"""
    
    def setUp(self):
        """Set up test data for API tests"""
        # Create test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )
        UserRole.objects.create(user=self.user, role=User.Role.PATIENT, is_primary=True)
        
        # Create test patient
        self.patient = Patient.objects.create(
            user=self.user,
            blood_type='A+',
            height=170.0,
            weight=70.0
        )
    
    def test_patient_dashboard_access(self):
        """Test patient dashboard access"""
        # This would test the dashboard endpoint
        # For now, just verify the patient exists
        self.assertIsNotNone(self.patient)
        self.assertEqual(self.patient.user, self.user)
    
    def test_health_metrics_trends(self):
        """Test health metrics trends functionality"""
        # Create some test metrics
        HealthMetric.objects.create(
            patient=self.patient,
            metric_type='blood_pressure',
            systolic=120,
            diastolic=80,
            status='normal',
            measured_at=timezone.now(),
            recorded_by=self.user
        )
        
        HealthMetric.objects.create(
            patient=self.patient,
            metric_type='blood_pressure',
            systolic=125,
            diastolic=85,
            status='elevated',
            measured_at=timezone.now(),
            recorded_by=self.user
        )
        
        # Verify metrics were created
        metrics = HealthMetric.objects.filter(patient=self.patient)
        self.assertEqual(metrics.count(), 2)
    
    def test_emergency_plan_access(self):
        """Test emergency plan access"""
        # Create emergency plan
        plan = EmergencyPlan.objects.create(
            patient=self.patient,
            blood_type='A+',
            allergies=['Penicillin'],
            chronic_conditions=['Hypertension']
        )
        
        # Verify plan was created
        self.assertIsNotNone(plan)
        self.assertEqual(plan.patient, self.patient)

class HealthcareFacilityTest(TestCase):
    """Test Healthcare Facility model and API endpoints"""

    def setUp(self):
        from rest_framework.test import APIClient
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='admin_doctor',
            email='doctor@hospital.gov.et',
            password='Password123!',
            first_name='Doctor',
            last_name='Admin'
        )
        UserRole.objects.create(user=self.user, role=User.Role.DOCTOR, is_primary=True)

        self.facility = HealthcareFacility.objects.create(
            facility_id='FAC-ADDIS-01',
            name='Black Lion Referral Hospital',
            facility_type=HealthcareFacility.FacilityType.HOSPITAL,
            registration_status=HealthcareFacility.RegistrationStatus.ACTIVE,
            address='Lideta District',
            city='Addis Ababa',
            region='Addis Ababa',
            phone_number='+251115511211',
            administrator_name='Dr. Getachew',
            administrator_contact='+251911000000',
            administrator_email='admin@blacklion.gov.et'
        )

    def test_facility_creation_and_attributes(self):
        """Test facility attributes and status"""
        self.assertEqual(self.facility.facility_id, 'FAC-ADDIS-01')
        self.assertEqual(self.facility.registration_status, 'active')
        self.assertTrue(self.facility.has_electronic_records)

    def test_facility_list_api_endpoint(self):
        """Test listing healthcare facilities via API"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/healthcare/facilities/')
        self.assertIn(response.status_code, [200, 201])
        data = response.data.get('results', response.data)
        self.assertTrue(len(data) >= 1)

class PrescriptionAPITest(TestCase):
    """Test Prescription refill requests and Symptom Log endpoints"""

    def setUp(self):
        from rest_framework.test import APIClient
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='patient_user_rx',
            email='patient_rx@example.com',
            password='Password123!',
            first_name='Patient',
            last_name='Rx'
        )
        UserRole.objects.create(user=self.user, role=User.Role.PATIENT, is_primary=True)

        self.patient = Patient.objects.create(
            user=self.user,
            blood_type='B+',
            height=165.0,
            weight=60.0
        )

        self.prescription = Prescription.objects.create(
            patient=self.patient,
            medication_name='Amoxicillin',
            generic_name='Amoxicillin',
            dosage='500mg',
            frequency='Three times daily',
            duration='7 days',
            quantity='21 capsules',
            prescribed_by='Dr. Abebe',
            prescribed_date=date.today(),
            status='active',
            refills_remaining=2
        )

    def test_prescription_refill_success(self):
        """Test successful prescription refill request"""
        self.client.force_authenticate(user=self.user)
        response = self.client.post(f'/api/healthcare/prescriptions/{self.prescription.id}/refill_request/')
        self.assertEqual(response.status_code, 200)
        self.prescription.refresh_from_db()
        self.assertEqual(self.prescription.refills_remaining, 1)

    def test_prescription_refill_no_refills(self):
        """Test prescription refill request when no refills remain"""
        self.prescription.refills_remaining = 0
        self.prescription.save()

        self.client.force_authenticate(user=self.user)
        response = self.client.post(f'/api/healthcare/prescriptions/{self.prescription.id}/refill_request/')
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.data)
