# Generated manually for multi-role system

from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


def migrate_existing_users_to_roles(apps, schema_editor):
    """Migrate existing users from single role to UserRole model"""
    User = apps.get_model('users', 'User')
    UserRole = apps.get_model('users', 'UserRole')
    
    # Get all existing users
    for user in User.objects.all():
        # Try to get the old role field (it might still exist during migration)
        try:
            old_role = getattr(user, 'role', 'patient')  # Default to patient if no role
        except:
            old_role = 'patient'  # Default fallback
        
        # Create UserRole for the existing role
        UserRole.objects.create(
            user=user,
            role=old_role,
            is_primary=True,
            is_active=True,
            is_verified=True,  # Assume existing roles are verified
            assigned_date=django.utils.timezone.now(),
            assigned_reason='Migrated from single role system'
        )


def migrate_roles_back_to_single(apps, schema_editor):
    """Reverse migration: Convert UserRole back to single role field"""
    User = apps.get_model('users', 'User')
    UserRole = apps.get_model('users', 'UserRole')
    
    for user in User.objects.all():
        # Get primary role
        primary_role = user.user_roles.filter(is_primary=True, is_active=True).first()
        if primary_role:
            # Set the primary role as the user's role
            user.role = primary_role.role
            user.save()


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0001_initial'),
    ]

    operations = [
        # Create UserRole model
        migrations.CreateModel(
            name='UserRole',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('role', models.CharField(choices=[('patient', 'Patient'), ('doctor', 'Doctor'), ('nurse', 'Nurse'), ('admin', 'Administrator'), ('pharmacist', 'Pharmacist')], max_length=20)),
                ('is_primary', models.BooleanField(default=False, help_text='Primary role for default selection')),
                ('is_active', models.BooleanField(default=True, help_text='Whether this role is currently active')),
                ('assigned_date', models.DateTimeField(auto_now_add=True)),
                ('assigned_reason', models.TextField(blank=True, help_text='Reason for role assignment')),
                ('is_verified', models.BooleanField(default=False, help_text='Whether this role has been verified')),
                ('verified_date', models.DateTimeField(blank=True, null=True)),
                ('verification_notes', models.TextField(blank=True)),
                ('assigned_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='role_assignments_given', to='users.user')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='user_roles', to='users.user')),
                ('verified_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='role_verifications_given', to='users.user')),
            ],
            options={
                'verbose_name': 'User Role',
                'verbose_name_plural': 'User Roles',
                'db_table': 'user_roles',
                'ordering': ['-is_primary', '-assigned_date'],
            },
        ),
        
        # Add unique constraint
        migrations.AlterUniqueTogether(
            name='userrole',
            unique_together={('user', 'role')},
        ),
        
        # Remove old role field from User model
        migrations.RemoveField(
            model_name='user',
            name='role',
        ),
        
        # Data migration: Convert existing users to new role system
        migrations.RunPython(
            code=migrate_existing_users_to_roles,
            reverse_code=migrate_roles_back_to_single,
        ),
    ] 