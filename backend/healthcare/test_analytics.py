from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from django.utils import timezone
from users.models import UserRole
from healthcare.models import Patient, HealthMetric

User = get_user_model()

class HealthcareAnalyticsTest(TestCase):
    """Unit test suite for health analytics, system stats, and metrics APIs"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='analytics_user',
            email='analytics@emedid.et',
            password='Password123!',
            first_name='Analytics',
            last_name='User'
        )
        UserRole.objects.create(user=self.user, role=User.Role.PATIENT, is_primary=True)
        self.patient = Patient.objects.create(user=self.user, blood_type='AB+')

        self.metric = HealthMetric.objects.create(
            patient=self.patient,
            metric_type='blood_pressure',
            systolic=120,
            diastolic=80,
            value=120.0,
            unit='mmHg',
            status='normal',
            measured_at=timezone.now()
        )

    def test_health_metric_creation(self):
        """Test HealthMetric model creation and values"""
        self.assertEqual(self.metric.metric_type, 'blood_pressure')
        self.assertEqual(self.metric.systolic, 120)
        self.assertEqual(self.metric.unit, 'mmHg')

    def test_patient_health_metrics_api(self):
        """Test fetching patient health metrics list API"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/healthcare/health-metrics/')
        self.assertIn(response.status_code, [200, 201])
        data = response.data.get('results', response.data)
        self.assertTrue(len(data) >= 1)
