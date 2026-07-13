from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from users.models import UserRole

User = get_user_model()

class SystemStatsAPITest(TestCase):
    """Unit test suite for system statistics and dashboard aggregation endpoints"""

    def setUp(self):
        self.client = APIClient()
        self.admin_user = User.objects.create_user(
            username='stats_admin',
            email='stats@emedid.gov.et',
            password='Password123!',
            first_name='Stats',
            last_name='Admin'
        )
        UserRole.objects.create(user=self.admin_user, role=User.Role.ADMIN, is_primary=True)

    def test_system_stats_api_endpoint(self):
        """Test GET /api/users/system-stats/ endpoint"""
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get('/api/users/system-stats/')
        self.assertIn(response.status_code, [200, 201])
        data = response.data.get('data', response.data)
        self.assertIsNotNone(data)
