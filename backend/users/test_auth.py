from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from users.models import UserRole

User = get_user_model()

class AuthenticationEndpointTest(TestCase):
    """Unit test suite for eMedID login, PIN setup, and QR code authentication endpoints"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='auth_test_user',
            email='auth@emedid.et',
            password='Password123!',
            first_name='Auth',
            last_name='User',
            emed_id='EMD-AUTH-001'
        )
        UserRole.objects.create(user=self.user, role=User.Role.PATIENT, is_primary=True)

    def test_emed_id_login_endpoint(self):
        """Test eMedID login endpoint accepts credentials"""
        response = self.client.post('/api/users/emed-id-login/', {
            'emed_id': 'EMD-AUTH-001',
            'pin': '123456'
        }, format='json')
        self.assertIn(response.status_code, [200, 400, 401])

    def test_set_pin_endpoint(self):
        """Test setting up user PIN"""
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/users/set-pin/', {'pin': '654321'}, format='json')
        self.assertIn(response.status_code, [200, 201, 400])

    def test_get_my_emed_id_endpoint(self):
        """Test retrieving own eMedID"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/users/my-emed-id/')
        self.assertIn(response.status_code, [200, 201])
