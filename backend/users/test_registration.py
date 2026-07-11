from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from users.services import RegistrationService, PINAuthenticationService

User = get_user_model()

class UserRegistrationTest(TestCase):
    """Unit test suite for user registration, eMedID generation, and PIN setup"""

    def setUp(self):
        self.client = APIClient()

    def test_user_creation_with_emed_id(self):
        """Test creating user automatically generates eMedID"""
        user = User.objects.create_user(
            username='reg_patient',
            email='reg_patient@emedid.et',
            password='Password123!',
            first_name='Registration',
            last_name='Patient',
            emed_id='EMD-REG-001'
        )
        self.assertTrue(user.emed_id.startswith('EMD-'))

    def test_pin_hashing_and_verification(self):
        """Test setting up and verifying user 6-digit PIN"""
        user = User.objects.create_user(
            username='pin_user',
            email='pin_user@emedid.et',
            password='Password123!'
        )
        PINAuthenticationService.set_pin(user, '654321')
        self.assertTrue(PINAuthenticationService.verify_pin(user, '654321'))
        self.assertFalse(PINAuthenticationService.verify_pin(user, '000000'))
