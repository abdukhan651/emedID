# Generated manually for eMedID authentication system

from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0006_rename_audit_logs_user_timestamp_idx_audit_logs_user_id_88267f_idx_and_more'),
        ('healthcare', '0004_healthcarefacility_can_access_shared_records_and_more'),
    ]

    operations = [
        # Add eMedID fields to User model
        migrations.AddField(
            model_name='user',
            name='emed_id',
            field=models.CharField(blank=True, help_text='Public-facing health ID (e.g., EMD-8723)', max_length=20, null=True, unique=True),
        ),
        migrations.AddField(
            model_name='user',
            name='emed_id_generated_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='user',
            name='emed_id_status',
            field=models.CharField(choices=[('active', 'Active'), ('suspended', 'Suspended'), ('expired', 'Expired'), ('revoked', 'Revoked')], default='active', max_length=20),
        ),
        
        # Add PIN authentication fields to User model
        migrations.AddField(
            model_name='user',
            name='pin_hash',
            field=models.CharField(blank=True, help_text='Hashed 6-digit PIN for daily login', max_length=255),
        ),
        migrations.AddField(
            model_name='user',
            name='pin_set_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='user',
            name='pin_attempts',
            field=models.IntegerField(default=0, help_text='Failed PIN attempts counter'),
        ),
        migrations.AddField(
            model_name='user',
            name='pin_locked_until',
            field=models.DateTimeField(blank=True, null=True),
        ),
        
        # Create AccessToken model
        migrations.CreateModel(
            name='AccessToken',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('token_id', models.CharField(help_text='Unique token identifier', max_length=100, unique=True)),
                ('token_type', models.CharField(choices=[('consent_grant', 'Consent Grant'), ('emergency_access', 'Emergency Access'), ('kiosk_access', 'Kiosk Access'), ('temporary_access', 'Temporary Access'), ('qr_code_access', 'QR Code Access')], max_length=20)),
                ('status', models.CharField(choices=[('active', 'Active'), ('used', 'Used'), ('expired', 'Expired'), ('revoked', 'Revoked')], default='active', max_length=20)),
                ('access_scope', models.JSONField(default=dict, help_text='What data can be accessed with this token')),
                ('permissions', models.JSONField(default=list, help_text='List of permissions granted')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('expires_at', models.DateTimeField()),
                ('used_at', models.DateTimeField(blank=True, null=True)),
                ('revoked_at', models.DateTimeField(blank=True, null=True)),
                ('usage_count', models.IntegerField(default=0)),
                ('last_used_at', models.DateTimeField(blank=True, null=True)),
                ('last_used_ip', models.GenericIPAddressField(blank=True, null=True)),
                ('purpose', models.CharField(blank=True, help_text='Purpose of access', max_length=200)),
                ('clinical_justification', models.TextField(blank=True)),
                ('notes', models.TextField(blank=True)),
                ('facility', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to='healthcare.healthcarefacility')),
                ('granted_by', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='access_tokens_granted', to='users.user')),
                ('granted_to', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='access_tokens_received_as_provider', to='users.user')),
                ('patient', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='access_tokens_received', to='users.user')),
                ('revoked_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='tokens_revoked', to='users.user')),
            ],
            options={
                'verbose_name': 'Access Token',
                'verbose_name_plural': 'Access Tokens',
                'db_table': 'access_tokens',
                'ordering': ['-created_at'],
            },
        ),
        
        # Create QRCodeAccess model
        migrations.CreateModel(
            name='QRCodeAccess',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('qr_id', models.CharField(help_text='Unique QR code identifier', max_length=100, unique=True)),
                ('qr_type', models.CharField(choices=[('emergency_info', 'Emergency Information'), ('medical_summary', 'Medical Summary'), ('prescription_verification', 'Prescription Verification'), ('appointment_access', 'Appointment Access'), ('full_record_access', 'Full Record Access')], max_length=30)),
                ('qr_data', models.TextField(help_text='QR code data (URL or encoded data)')),
                ('qr_image_path', models.CharField(blank=True, help_text='Path to generated QR image', max_length=255)),
                ('scan_count', models.IntegerField(default=0)),
                ('last_scanned_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('expires_at', models.DateTimeField()),
                ('is_active', models.BooleanField(default=True)),
                ('access_token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='qr_codes', to='users.accesstoken')),
                ('last_scanned_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='qr_scans_performed', to='users.user')),
                ('patient', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='qr_codes', to='users.user')),
            ],
            options={
                'verbose_name': 'QR Code Access',
                'verbose_name_plural': 'QR Code Access',
                'db_table': 'qr_code_access',
                'ordering': ['-created_at'],
            },
        ),
        
        # Create OfflineAccessToken model
        migrations.CreateModel(
            name='OfflineAccessToken',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('token_id', models.CharField(max_length=100, unique=True)),
                ('offline_scope', models.CharField(choices=[('read_only', 'Read Only'), ('limited_write', 'Limited Write'), ('full_access', 'Full Access'), ('emergency_only', 'Emergency Only')], max_length=20)),
                ('allowed_patients', models.JSONField(default=list, help_text='List of patient IDs this token can access')),
                ('allowed_actions', models.JSONField(default=list, help_text='List of allowed actions')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('expires_at', models.DateTimeField()),
                ('last_sync_at', models.DateTimeField(blank=True, null=True)),
                ('is_active', models.BooleanField(default=True)),
                ('usage_count', models.IntegerField(default=0)),
                ('last_used_at', models.DateTimeField(blank=True, null=True)),
                ('pending_changes', models.JSONField(default=list, help_text='Changes made offline that need to be synced')),
                ('sync_status', models.CharField(choices=[('pending', 'Pending Sync'), ('syncing', 'Syncing'), ('synced', 'Synced'), ('failed', 'Sync Failed')], default='pending', max_length=20)),
                ('facility', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='healthcare.healthcarefacility')),
                ('health_worker', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='offline_tokens', to='users.user')),
            ],
            options={
                'verbose_name': 'Offline Access Token',
                'verbose_name_plural': 'Offline Access Tokens',
                'db_table': 'offline_access_tokens',
                'ordering': ['-created_at'],
            },
        ),
        
        # Create EmergencyAccessLog model
        migrations.CreateModel(
            name='EmergencyAccessLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('emergency_type', models.CharField(choices=[('medical_emergency', 'Medical Emergency'), ('trauma', 'Trauma'), ('cardiac_arrest', 'Cardiac Arrest'), ('respiratory_distress', 'Respiratory Distress'), ('unconscious', 'Unconscious'), ('other', 'Other')], max_length=30)),
                ('emergency_description', models.TextField()),
                ('clinical_justification', models.TextField()),
                ('data_accessed', models.JSONField(default=list, help_text='Types of data accessed')),
                ('access_duration', models.IntegerField(blank=True, help_text='Duration of access in seconds', null=True)),
                ('access_location', models.CharField(blank=True, max_length=200)),
                ('ip_address', models.GenericIPAddressField()),
                ('user_agent', models.TextField()),
                ('access_time', models.DateTimeField(auto_now_add=True)),
                ('access_ended_at', models.DateTimeField(blank=True, null=True)),
                ('requires_follow_up', models.BooleanField(default=False)),
                ('follow_up_notes', models.TextField(blank=True)),
                ('follow_up_completed', models.BooleanField(default=False)),
                ('access_token', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='users.accesstoken')),
                ('accessed_by', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='emergency_accesses_performed', to='users.user')),
                ('facility', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to='healthcare.healthcarefacility')),
                ('patient', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='emergency_access_logs', to='users.user')),
            ],
            options={
                'verbose_name': 'Emergency Access Log',
                'verbose_name_plural': 'Emergency Access Logs',
                'db_table': 'emergency_access_logs',
                'ordering': ['-access_time'],
            },
        ),
        
        # Add indexes for performance
        migrations.AddIndex(
            model_name='accesstoken',
            index=models.Index(fields=['token_id'], name='access_tokens_token_id_idx'),
        ),
        migrations.AddIndex(
            model_name='accesstoken',
            index=models.Index(fields=['patient', 'status'], name='access_tokens_patient_status_idx'),
        ),
        migrations.AddIndex(
            model_name='accesstoken',
            index=models.Index(fields=['token_type', 'status'], name='access_tokens_type_status_idx'),
        ),
        migrations.AddIndex(
            model_name='accesstoken',
            index=models.Index(fields=['expires_at'], name='access_tokens_expires_at_idx'),
        ),
        
        migrations.AddIndex(
            model_name='qrcodeaccess',
            index=models.Index(fields=['qr_id'], name='qr_code_access_qr_id_idx'),
        ),
        migrations.AddIndex(
            model_name='qrcodeaccess',
            index=models.Index(fields=['patient', 'is_active'], name='qr_code_access_patient_active_idx'),
        ),
        migrations.AddIndex(
            model_name='qrcodeaccess',
            index=models.Index(fields=['qr_type', 'is_active'], name='qr_code_access_type_active_idx'),
        ),
        
        migrations.AddIndex(
            model_name='offlineaccesstoken',
            index=models.Index(fields=['token_id'], name='offline_access_tokens_token_id_idx'),
        ),
        migrations.AddIndex(
            model_name='offlineaccesstoken',
            index=models.Index(fields=['health_worker', 'is_active'], name='offline_access_tokens_worker_active_idx'),
        ),
        migrations.AddIndex(
            model_name='offlineaccesstoken',
            index=models.Index(fields=['facility', 'is_active'], name='offline_access_tokens_facility_active_idx'),
        ),
        
        migrations.AddIndex(
            model_name='emergencyaccesslog',
            index=models.Index(fields=['patient', 'access_time'], name='emergency_access_logs_patient_time_idx'),
        ),
        migrations.AddIndex(
            model_name='emergencyaccesslog',
            index=models.Index(fields=['accessed_by', 'access_time'], name='emergency_access_logs_accessed_by_time_idx'),
        ),
        migrations.AddIndex(
            model_name='emergencyaccesslog',
            index=models.Index(fields=['emergency_type', 'access_time'], name='emergency_access_logs_type_time_idx'),
        ),
    ] 