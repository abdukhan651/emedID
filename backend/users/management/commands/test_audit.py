from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from users.services import AuditService
from users.models import AuditLog, DataAccessLog, ConsentLog

User = get_user_model()

class Command(BaseCommand):
    help = 'Test the audit logging system'

    def handle(self, *args, **options):
        self.stdout.write('Testing audit logging system...')
        
        # Create a test user if none exists
        user, created = User.objects.get_or_create(
            username='test_audit_user',
            defaults={
                'email': 'test@example.com',
                'first_name': 'Test',
                'last_name': 'User'
            }
        )
        
        if created:
            self.stdout.write(f'Created test user: {user.username}')
        else:
            self.stdout.write(f'Using existing test user: {user.username}')
        
        # Test audit log creation
        try:
            audit_log = AuditService.log_audit_event(
                user=user,
                action='test',
                severity='low',
                description='Test audit log entry',
                resource_type='test_resource',
                resource_id='123',
                resource_name='Test Resource'
            )
            self.stdout.write(
                self.style.SUCCESS(f'✓ Audit log created: {audit_log.id}')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'✗ Failed to create audit log: {e}')
            )
        
        # Test data access log creation
        try:
            data_access_log = AuditService.log_data_access(
                user=user,
                access_type='view',
                data_type='patient_record',
                patient_id='P123',
                patient_name='John Doe',
                resource_id='123',
                resource_summary='Test data access',
                purpose='treatment'
            )
            self.stdout.write(
                self.style.SUCCESS(f'✓ Data access log created: {data_access_log.id}')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'✗ Failed to create data access log: {e}')
            )
        
        # Test consent log creation
        try:
            consent_log = AuditService.log_consent(
                user=user,
                consent_type='data_processing',
                consent_action='granted',
                consent_id='C123',
                patient_id='P123',
                consent_text='I consent to data processing'
            )
            self.stdout.write(
                self.style.SUCCESS(f'✓ Consent log created: {consent_log.id}')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'✗ Failed to create consent log: {e}')
            )
        
        # Display summary
        audit_count = AuditLog.objects.count()
        data_access_count = DataAccessLog.objects.count()
        consent_count = ConsentLog.objects.count()
        
        self.stdout.write('\n' + '='*50)
        self.stdout.write('AUDIT SYSTEM SUMMARY:')
        self.stdout.write('='*50)
        self.stdout.write(f'Total Audit Logs: {audit_count}')
        self.stdout.write(f'Total Data Access Logs: {data_access_count}')
        self.stdout.write(f'Total Consent Logs: {consent_count}')
        self.stdout.write('='*50)
        
        if audit_count > 0 and data_access_count > 0 and consent_count > 0:
            self.stdout.write(
                self.style.SUCCESS('✓ Audit system is working correctly!')
            )
        else:
            self.stdout.write(
                self.style.WARNING('⚠ Some audit components may not be working')
            ) 