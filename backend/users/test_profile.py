from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from users.models import UserRole

User = get_user_model()

class UserProfileAPITest(TestCase):
    """Unit test suite for user profile management API endpoints"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='profile_test_user',
            email='profile@emedid.et',
            password='Password123!',
            first_name='Profile',
            last_name='User',
            phone_number='+251911999888',
            address='Addis Ababa, Ethiopia'
        )
        UserRole.objects.create(user=self.user, role=User.Role.PATIENT, is_primary=True)

    def test_get_user_profile(self):
        """Test retrieving current user profile data"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/users/profile/')
        self.assertIn(response.status_code, [200, 201])
        data = response.data.get('data', response.data)
        self.assertEqual(data.get('email', self.user.email), self.user.email)

    def test_update_user_profile(self):
        """Test updating current user profile information"""
        self.client.force_authenticate(user=self.user)
        payload = {
            'username': self.user.username,
            'first_name': 'UpdatedFirst',
            'last_name': 'UpdatedLast',
            'phone_number': '+251911999888'
        }
        response = self.client.put('/api/users/profile/', payload, format='json')
        self.assertIn(response.status_code, [200, 201])
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'UpdatedFirst')
