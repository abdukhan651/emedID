# Generated manually for permission system

from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0003_add_role_verification'),
    ]

    operations = [
        # Create Permission model
        migrations.CreateModel(
            name='Permission',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('code', models.CharField(help_text='Unique permission code (e.g., \'patient_record_read\')', max_length=100, unique=True)),
                ('name', models.CharField(help_text='Human-readable permission name', max_length=200)),
                ('description', models.TextField(help_text='Detailed description of the permission')),
                ('category', models.CharField(choices=[('patient', 'Patient Management'), ('medical', 'Medical Records'), ('appointment', 'Appointments'), ('prescription', 'Prescriptions'), ('emergency', 'Emergency Services'), ('admin', 'Administration'), ('verification', 'Role Verification'), ('audit', 'Audit & Compliance')], max_length=20)),
                ('action', models.CharField(choices=[('create', 'Create'), ('read', 'Read'), ('update', 'Update'), ('delete', 'Delete'), ('approve', 'Approve'), ('reject', 'Reject'), ('export', 'Export'), ('import', 'Import')], max_length=20)),
                ('resource', models.CharField(help_text='Resource this permission applies to (e.g., \'patient_record\')', max_length=50)),
                ('is_system', models.BooleanField(default=False, help_text='System permission that cannot be modified')),
                ('is_dangerous', models.BooleanField(default=False, help_text='Permission that requires special care')),
                ('requires_verification', models.BooleanField(default=False, help_text='Requires verified role to use')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'Permission',
                'verbose_name_plural': 'Permissions',
                'db_table': 'permissions',
                'ordering': ['category', 'resource', 'action'],
            },
        ),
        
        # Create RolePermission model
        migrations.CreateModel(
            name='RolePermission',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('role', models.CharField(choices=[('patient', 'Patient'), ('doctor', 'Doctor'), ('nurse', 'Nurse'), ('admin', 'Administrator'), ('pharmacist', 'Pharmacist')], max_length=20)),
                ('is_active', models.BooleanField(default=True, help_text='Whether this permission is currently active')),
                ('assigned_date', models.DateTimeField(auto_now_add=True)),
                ('assigned_reason', models.TextField(blank=True, help_text='Reason for permission assignment')),
                ('assigned_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='role_permission_assignments_given', to='users.user')),
                ('permission', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='role_permissions', to='users.permission')),
            ],
            options={
                'verbose_name': 'Role Permission',
                'verbose_name_plural': 'Role Permissions',
                'db_table': 'role_permissions',
                'unique_together': [('role', 'permission')],
                'ordering': ['role', 'permission__category', 'permission__resource'],
            },
        ),
        
        # Create UserPermission model
        migrations.CreateModel(
            name='UserPermission',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('is_active', models.BooleanField(default=True, help_text='Whether this permission is currently active')),
                ('is_granted', models.BooleanField(default=True, help_text='True to grant, False to deny (override role permissions)')),
                ('assigned_date', models.DateTimeField(auto_now_add=True)),
                ('assigned_reason', models.TextField(blank=True, help_text='Reason for permission assignment')),
                ('expiry_date', models.DateTimeField(blank=True, help_text='When this permission expires', null=True)),
                ('assigned_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='user_permission_assignments_given', to='users.user')),
                ('permission', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='user_permissions', to='users.permission')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='user_permissions', to='users.user')),
            ],
            options={
                'verbose_name': 'User Permission',
                'verbose_name_plural': 'User Permissions',
                'db_table': 'user_permissions',
                'unique_together': [('user', 'permission')],
                'ordering': ['user', 'permission__category', 'permission__resource'],
            },
        ),
    ] 