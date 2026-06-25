from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from users.models import UserRole
from users.services import PINAuthenticationService

User = get_user_model()

class UserAuthenticationTests(TestCase):
    """Unit tests for User authentication, PIN verification, and eMedID login"""

    def setUp(self):
        self.client = APIClient()
        self.username = "test_patient_user"
        self.email = "patient@example.com"
        self.password = "SecurePass123!"
        self.emed_id = "EMD-9999"
        self.pin = "123456"

        # Create test user
        self.user = User.objects.create_user(
            username=self.username,
            email=self.email,
            password=self.password,
            first_name="Test",
            last_name="Patient",
            emed_id=self.emed_id,
            is_active=True
        )
        UserRole.objects.create(user=self.user, role=User.Role.PATIENT, is_primary=True, is_active=True)

        # Set user PIN
        PINAuthenticationService.set_user_pin(self.user, self.pin)

    def test_user_creation_and_emed_id(self):
        """Test user fields and eMedID assignment"""
        self.assertEqual(self.user.emed_id, "EMD-9999")
        self.assertTrue(self.user.is_active)
        self.assertEqual(self.user.user_roles.first().role, User.Role.PATIENT)

    def test_pin_verification_success(self):
        """Test successful PIN verification using PINAuthenticationService"""
        authenticated_user = PINAuthenticationService.authenticate_with_pin(self.emed_id, self.pin)
        self.assertIsNotNone(authenticated_user)
        self.assertEqual(authenticated_user.id, self.user.id)

    def test_pin_verification_failure(self):
        """Test failed PIN verification with wrong PIN"""
        authenticated_user = PINAuthenticationService.authenticate_with_pin(self.emed_id, "000000")
        self.assertIsNone(authenticated_user)

    def test_emed_id_login_api_success(self):
        """Test eMedID login API endpoint with valid credentials"""
        response = self.client.post('/api/users/emed-id-login/', {
            'emed_id': self.emed_id,
            'pin': self.pin
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data.get('success'))
        self.assertIn('access_token', response.data['data'])
        self.assertIn('refresh_token', response.data['data'])

    def test_emed_id_login_api_invalid_pin(self):
        """Test eMedID login API endpoint with invalid PIN"""
        response = self.client.post('/api/users/emed-id-login/', {
            'emed_id': self.emed_id,
            'pin': '999999'
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(response.data.get('success'))
        self.assertEqual(response.data.get('error'), 'Invalid eMedID or PIN')

    def test_emed_id_login_api_missing_fields(self):
        """Test eMedID login API endpoint with missing fields"""
        response = self.client.post('/api/users/emed-id-login/', {
            'emed_id': self.emed_id
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data.get('success'))
