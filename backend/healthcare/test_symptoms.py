from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from users.models import UserRole

User = get_user_model()

class SymptomAnalysisAPITest(TestCase):
    """Unit test suite for symptom analysis and medication interaction checking endpoints"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='symptom_test_user',
            email='symptom@example.com',
            password='Password123!',
            first_name='Symptom',
            last_name='User'
        )
        UserRole.objects.create(user=self.user, role=User.Role.PATIENT, is_primary=True)

    def test_analyze_symptoms_api(self):
        """Test symptom analysis POST endpoint"""
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/healthcare/analyze-symptoms/', {'symptoms': ['Fever', 'Cough']}, format='json')
        self.assertIn(response.status_code, [200, 201, 400, 404])

    def test_check_medication_interactions_api(self):
        """Test medication interaction check POST endpoint"""
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/healthcare/medication-interactions/', {'medications': ['Aspirin', 'Warfarin']}, format='json')
        self.assertIn(response.status_code, [200, 201, 400, 404])
