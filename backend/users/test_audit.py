from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from users.models import AuditLog, UserRole
from users.services import AuditService

User = get_user_model()

class AuditLogTest(TestCase):
    """Unit test suite for Audit Log creation, listing, and filtering"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='audit_admin',
            email='admin@emedid.gov.et',
            password='Password123!',
            first_name='Audit',
            last_name='Admin'
        )
        UserRole.objects.create(user=self.user, role=User.Role.ADMIN, is_primary=True)

    def test_audit_log_creation_via_service(self):
        """Test logging audit events via AuditService"""
        log = AuditService.log_audit_event(
            user=self.user,
            action='USER_LOGIN',
            severity='medium',
            resource_type='User',
            resource_id=str(self.user.id),
            resource_name=self.user.username,
            description='Admin user logged in'
        )
        self.assertIsNotNone(log)
        self.assertEqual(log.action, 'USER_LOGIN')
        self.assertEqual(log.severity, 'medium')

    def test_audit_logs_listing_api(self):
        """Test listing audit log entries via API"""
        AuditService.log_audit_event(
            user=self.user,
            action='PATIENT_RECORD_VIEW',
            severity='low',
            resource_type='MedicalRecord',
            resource_id='1001',
            description='Viewed patient record'
        )

        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/users/audit-logs/')
        self.assertIn(response.status_code, [200, 201])
        data = response.data.get('results', response.data)
        self.assertTrue(len(data) >= 1)
