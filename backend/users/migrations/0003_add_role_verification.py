# Generated manually for role verification system

from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0002_add_user_roles'),
    ]

    operations = [
        # Create RoleVerificationRequest model
        migrations.CreateModel(
            name='RoleVerificationRequest',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('requested_role', models.CharField(choices=[('patient', 'Patient'), ('doctor', 'Doctor'), ('nurse', 'Nurse'), ('admin', 'Administrator'), ('pharmacist', 'Pharmacist')], max_length=20)),
                ('request_type', models.CharField(choices=[('new_role', 'New Role Request'), ('role_upgrade', 'Role Upgrade'), ('role_reactivation', 'Role Reactivation')], default='new_role', max_length=20)),
                ('status', models.CharField(choices=[('pending', 'Pending Review'), ('approved', 'Approved'), ('rejected', 'Rejected'), ('cancelled', 'Cancelled')], default='pending', max_length=20)),
                ('reason', models.TextField(help_text='Reason for requesting this role')),
                ('additional_info', models.JSONField(blank=True, default=dict, help_text='Additional information provided by user')),
                ('review_date', models.DateTimeField(blank=True, null=True)),
                ('admin_notes', models.TextField(blank=True, help_text='Admin notes during review')),
                ('rejection_reason', models.TextField(blank=True, help_text='Reason for rejection if applicable')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('reviewed_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='verification_reviews_given', to='users.user')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='verification_requests', to='users.user')),
            ],
            options={
                'verbose_name': 'Role Verification Request',
                'verbose_name_plural': 'Role Verification Requests',
                'db_table': 'role_verification_requests',
                'ordering': ['-created_at'],
            },
        ),
        
        # Create RoleVerificationDocument model
        migrations.CreateModel(
            name='RoleVerificationDocument',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('document_type', models.CharField(choices=[('medical_license', 'Medical License'), ('nursing_license', 'Nursing License'), ('specialization_certificate', 'Specialization Certificate'), ('department_approval', 'Department Approval'), ('organization_approval', 'Organization Approval'), ('security_clearance', 'Security Clearance'), ('id_document', 'ID Document'), ('other', 'Other')], max_length=30)),
                ('document_name', models.CharField(max_length=255)),
                ('document_file', models.FileField(upload_to='verification_documents/')),
                ('file_size', models.IntegerField(help_text='File size in bytes')),
                ('file_type', models.CharField(help_text='MIME type of the file', max_length=50)),
                ('is_verified', models.BooleanField(default=False, help_text='Whether this document has been verified')),
                ('verification_date', models.DateTimeField(blank=True, null=True)),
                ('verification_notes', models.TextField(blank=True)),
                ('uploaded_at', models.DateTimeField(auto_now_add=True)),
                ('verified_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='document_verifications_given', to='users.user')),
                ('verification_request', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='documents', to='users.roleverificationrequest')),
            ],
            options={
                'verbose_name': 'Role Verification Document',
                'verbose_name_plural': 'Role Verification Documents',
                'db_table': 'role_verification_documents',
                'ordering': ['-uploaded_at'],
            },
        ),
    ] 