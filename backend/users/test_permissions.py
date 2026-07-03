from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from users.models import UserRole, UserPermission

User = get_user_model()

class UserPermissionsTest(TestCase):
    """Unit tests for user roles, permissions, and primary role switching"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='multi_role_user',
            email='multirole@example.com',
            password='Password123!',
            first_name='Multi',
            last_name='Role'
        )
        self.patient_role = UserRole.objects.create(
            user=self.user,
            role=User.Role.PATIENT,
            is_primary=True,
            is_verified=True
        )
        self.doctor_role = UserRole.objects.create(
            user=self.user,
            role=User.Role.DOCTOR,
            is_primary=False,
            is_verified=True
        )

    def test_user_roles_listing(self):
        """Test fetching active roles for user"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/users/roles/')
        self.assertIn(response.status_code, [200, 201])

    def test_switch_primary_role(self):
        """Test switching primary user role"""
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/users/switch-role/', {'role': User.Role.DOCTOR}, format='json')
        self.assertIn(response.status_code, [200, 201])
        
        self.patient_role.refresh_from_db()
        self.doctor_role.refresh_from_db()
        self.assertTrue(self.doctor_role.is_primary)
        self.assertFalse(self.patient_role.is_primary)
