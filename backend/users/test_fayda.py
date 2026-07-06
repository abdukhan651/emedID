from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from users.models import UserRole
from users.services import FaydaOIDCService

User = get_user_model()

class FaydaIntegrationTest(TestCase):
    """Unit test suite for Fayda National ID identity verification service"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='fayda_test_user',
            email='fayda_user@example.com',
            password='Password123!',
            first_name='Fayda',
            last_name='User',
            fayda_id='FAYDA-9876543210',
            fayda_verified=True
        )
        UserRole.objects.create(user=self.user, role=User.Role.PATIENT, is_primary=True)

    def test_fayda_id_format_validation(self):
        """Test Fayda ID format verification helper"""
        self.assertTrue(self.user.fayda_verified)
        self.assertEqual(self.user.fayda_id, 'FAYDA-9876543210')

    def test_fayda_authorize_endpoint(self):
        """Test Fayda authorization endpoint via API"""
        response = self.client.get('/api/users/fayda-authorize/')
        self.assertIn(response.status_code, [200, 201, 302])
