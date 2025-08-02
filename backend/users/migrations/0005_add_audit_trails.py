# Generated manually for audit trails and compliance

from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0004_add_permissions'),
    ]

    operations = [
        # Create AuditLog model
        migrations.CreateModel(
            name='AuditLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('action', models.CharField(choices=[('login', 'Login'), ('logout', 'Logout'), ('register', 'Register'), ('password_change', 'Password Change'), ('profile_update', 'Profile Update'), ('role_assign', 'Role Assignment'), ('role_remove', 'Role Removal'), ('role_verify', 'Role Verification'), ('permission_grant', 'Permission Grant'), ('permission_revoke', 'Permission Revoke'), ('create', 'Create'), ('read', 'Read'), ('update', 'Update'), ('delete', 'Delete'), ('export', 'Export'), ('import', 'Import'), ('verification_request', 'Verification Request'), ('verification_approve', 'Verification Approve'), ('verification_reject', 'Verification Reject'), ('system_config', 'System Configuration'), ('backup', 'Backup'), ('restore', 'Restore'), ('suspicious_activity', 'Suspicious Activity'), ('security_alert', 'Security Alert'), ('access_denied', 'Access Denied')], max_length=30)),
                ('severity', models.CharField(choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')], default='low', max_length=20)),
                ('resource_type', models.CharField(blank=True, help_text='Type of resource accessed (e.g., \'patient_record\')', max_length=50)),
                ('resource_id', models.CharField(blank=True, help_text='ID of the resource accessed', max_length=50)),
                ('resource_name', models.CharField(blank=True, help_text='Human-readable resource name', max_length=200)),
                ('ip_address', models.GenericIPAddressField(blank=True, null=True)),
                ('user_agent', models.TextField(blank=True)),
                ('request_method', models.CharField(blank=True, max_length=10)),
                ('request_path', models.CharField(blank=True, max_length=500)),
                ('request_data', models.JSONField(blank=True, default=dict, help_text='Request data (sanitized)')),
                ('response_status', models.IntegerField(blank=True, null=True)),
                ('response_data', models.JSONField(blank=True, default=dict, help_text='Response data (sanitized)')),
                ('description', models.TextField(blank=True, help_text='Human-readable description of the action')),
                ('metadata', models.JSONField(blank=True, default=dict, help_text='Additional metadata')),
                ('timestamp', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='audit_logs', to='users.user')),
            ],
            options={
                'verbose_name': 'Audit Log',
                'verbose_name_plural': 'Audit Logs',
                'db_table': 'audit_logs',
                'ordering': ['-timestamp'],
            },
        ),
        
        # Create DataAccessLog model
        migrations.CreateModel(
            name='DataAccessLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('access_type', models.CharField(choices=[('view', 'View'), ('create', 'Create'), ('modify', 'Modify'), ('delete', 'Delete'), ('export', 'Export'), ('print', 'Print'), ('share', 'Share')], max_length=20)),
                ('data_type', models.CharField(choices=[('patient_record', 'Patient Record'), ('medical_record', 'Medical Record'), ('appointment', 'Appointment'), ('prescription', 'Prescription'), ('lab_result', 'Lab Result'), ('vital_sign', 'Vital Sign'), ('emergency_plan', 'Emergency Plan'), ('consent_form', 'Consent Form')], max_length=30)),
                ('patient_id', models.CharField(blank=True, help_text='Patient identifier', max_length=50)),
                ('patient_name', models.CharField(blank=True, help_text='Patient name (for reporting)', max_length=200)),
                ('resource_id', models.CharField(blank=True, max_length=50)),
                ('resource_summary', models.TextField(blank=True, help_text='Brief description of what was accessed')),
                ('purpose', models.CharField(blank=True, help_text='Purpose of access (treatment, payment, operations)', max_length=200)),
                ('clinical_justification', models.TextField(blank=True, help_text='Clinical justification for access')),
                ('ip_address', models.GenericIPAddressField()),
                ('user_agent', models.TextField()),
                ('session_id', models.CharField(blank=True, max_length=100)),
                ('access_time', models.DateTimeField(auto_now_add=True)),
                ('duration_seconds', models.IntegerField(blank=True, help_text='Duration of access in seconds', null=True)),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='data_access_logs', to='users.user')),
            ],
            options={
                'verbose_name': 'Data Access Log',
                'verbose_name_plural': 'Data Access Logs',
                'db_table': 'data_access_logs',
                'ordering': ['-access_time'],
            },
        ),
        
        # Create ConsentLog model
        migrations.CreateModel(
            name='ConsentLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('consent_type', models.CharField(choices=[('data_processing', 'Data Processing'), ('data_sharing', 'Data Sharing'), ('treatment', 'Treatment'), ('research', 'Research'), ('marketing', 'Marketing'), ('emergency', 'Emergency')], max_length=30)),
                ('consent_action', models.CharField(choices=[('granted', 'Granted'), ('withdrawn', 'Withdrawn'), ('modified', 'Modified'), ('expired', 'Expired'), ('renewed', 'Renewed')], max_length=20)),
                ('consent_id', models.CharField(blank=True, help_text='Unique consent identifier', max_length=100)),
                ('consent_version', models.CharField(blank=True, help_text='Version of consent document', max_length=20)),
                ('patient_id', models.CharField(blank=True, max_length=50)),
                ('patient_name', models.CharField(blank=True, max_length=200)),
                ('consent_text', models.TextField(blank=True, help_text='Text of the consent')),
                ('consent_document', models.FileField(blank=True, null=True, upload_to='consent_documents/')),
                ('valid_from', models.DateTimeField(blank=True, null=True)),
                ('valid_until', models.DateTimeField(blank=True, null=True)),
                ('witness_notes', models.TextField(blank=True)),
                ('signature_method', models.CharField(blank=True, help_text='Method used for consent (digital, biometric, etc.)', max_length=50)),
                ('timestamp', models.DateTimeField(auto_now_add=True)),
                ('ip_address', models.GenericIPAddressField()),
                ('user_agent', models.TextField()),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='consent_logs', to='users.user')),
                ('witnessed_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='witnessed_consents', to='users.user')),
            ],
            options={
                'verbose_name': 'Consent Log',
                'verbose_name_plural': 'Consent Logs',
                'db_table': 'consent_logs',
                'ordering': ['-timestamp'],
            },
        ),
        
        # Create ComplianceReport model
        migrations.CreateModel(
            name='ComplianceReport',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('report_type', models.CharField(choices=[('hipaa_audit', 'HIPAA Audit'), ('access_review', 'Access Review'), ('consent_review', 'Consent Review'), ('security_audit', 'Security Audit'), ('data_breach', 'Data Breach'), ('compliance_summary', 'Compliance Summary')], max_length=30)),
                ('status', models.CharField(choices=[('draft', 'Draft'), ('generated', 'Generated'), ('reviewed', 'Reviewed'), ('approved', 'Approved'), ('archived', 'Archived')], default='draft', max_length=20)),
                ('title', models.CharField(max_length=200)),
                ('description', models.TextField(blank=True)),
                ('report_period_start', models.DateTimeField()),
                ('report_period_end', models.DateTimeField()),
                ('report_file', models.FileField(blank=True, null=True, upload_to='compliance_reports/')),
                ('report_data', models.JSONField(blank=True, default=dict, help_text='Report data in JSON format')),
                ('generated_at', models.DateTimeField(auto_now_add=True)),
                ('review_notes', models.TextField(blank=True)),
                ('rejection_reason', models.TextField(blank=True, help_text='Reason for rejection if applicable')),
                ('approval_notes', models.TextField(blank=True)),
                ('tags', models.JSONField(blank=True, default=list, help_text='Tags for categorizing reports')),
                ('metadata', models.JSONField(blank=True, default=dict, help_text='Additional metadata')),
                ('approved_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='approved_reports', to='users.user')),
                ('generated_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='generated_reports', to='users.user')),
                ('reviewed_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='reviewed_reports', to='users.user')),
            ],
            options={
                'verbose_name': 'Compliance Report',
                'verbose_name_plural': 'Compliance Reports',
                'db_table': 'compliance_reports',
                'ordering': ['-generated_at'],
            },
        ),
        
        # Add indexes for better performance
        migrations.AddIndex(
            model_name='auditlog',
            index=models.Index(fields=['user', 'timestamp'], name='audit_logs_user_timestamp_idx'),
        ),
        migrations.AddIndex(
            model_name='auditlog',
            index=models.Index(fields=['action', 'timestamp'], name='audit_logs_action_timestamp_idx'),
        ),
        migrations.AddIndex(
            model_name='auditlog',
            index=models.Index(fields=['resource_type', 'resource_id'], name='audit_logs_resource_idx'),
        ),
        migrations.AddIndex(
            model_name='auditlog',
            index=models.Index(fields=['severity', 'timestamp'], name='audit_logs_severity_timestamp_idx'),
        ),
        migrations.AddIndex(
            model_name='dataaccesslog',
            index=models.Index(fields=['user', 'access_time'], name='data_access_logs_user_access_time_idx'),
        ),
        migrations.AddIndex(
            model_name='dataaccesslog',
            index=models.Index(fields=['patient_id', 'access_time'], name='data_access_logs_patient_access_time_idx'),
        ),
        migrations.AddIndex(
            model_name='dataaccesslog',
            index=models.Index(fields=['data_type', 'access_time'], name='data_access_logs_data_type_access_time_idx'),
        ),
        migrations.AddIndex(
            model_name='dataaccesslog',
            index=models.Index(fields=['access_type', 'access_time'], name='data_access_logs_access_type_access_time_idx'),
        ),
        migrations.AddIndex(
            model_name='consentlog',
            index=models.Index(fields=['user', 'timestamp'], name='consent_logs_user_timestamp_idx'),
        ),
        migrations.AddIndex(
            model_name='consentlog',
            index=models.Index(fields=['patient_id', 'timestamp'], name='consent_logs_patient_timestamp_idx'),
        ),
        migrations.AddIndex(
            model_name='consentlog',
            index=models.Index(fields=['consent_type', 'timestamp'], name='consent_logs_consent_type_timestamp_idx'),
        ),
        migrations.AddIndex(
            model_name='consentlog',
            index=models.Index(fields=['consent_action', 'timestamp'], name='consent_logs_consent_action_timestamp_idx'),
        ),
        migrations.AddIndex(
            model_name='compliancereport',
            index=models.Index(fields=['report_type', 'generated_at'], name='compliance_reports_type_generated_idx'),
        ),
        migrations.AddIndex(
            model_name='compliancereport',
            index=models.Index(fields=['status', 'generated_at'], name='compliance_reports_status_generated_idx'),
        ),
        migrations.AddIndex(
            model_name='compliancereport',
            index=models.Index(fields=['generated_by', 'generated_at'], name='compliance_reports_generated_by_idx'),
        ),
    ] 