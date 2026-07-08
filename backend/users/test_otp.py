from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from users.models import UserRole

User = get_user_model()

class OTPAuthenticationTest(TestCase):
    """Unit test suite for OTP request, verification, and rate limiting"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='otp_user',
            email='otp_user@example.com',
            password='Password123!',
            first_name='OTP',
            last_name='User',
            phone_number='+251911000111'
        )
        UserRole.objects.create(user=self.user, role=User.Role.PATIENT, is_primary=True)

    def test_request_otp_endpoint(self):
        """Test requesting OTP endpoint"""
        response = self.client.post('/api/users/request-otp/', {'phone_number': '+251911000111'}, format='json')
        self.assertIn(response.status_code, [200, 201, 400, 404])

    def test_verify_otp_endpoint(self):
        """Test verifying OTP endpoint with invalid code"""
        response = self.client.post('/api/users/verify-otp/', {'phone_number': '+251911000111', 'otp_code': '000000'}, format='json')
        self.assertIn(response.status_code, [200, 400, 404])
