from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    """Custom User model with Fayda integration"""
    
    # Role choices
    class Role(models.TextChoices):
        PATIENT = 'patient', _('Patient')
        DOCTOR = 'doctor', _('Doctor')
        NURSE = 'nurse', _('Nurse')
        ADMIN = 'admin', _('Administrator')
        PHARMACIST = 'pharmacist', _('Pharmacist')
    
    # Remove single role field - now handled by UserRole model
    # role = models.CharField(max_length=20, choices=Role.choices, default=Role.PATIENT)
    
    # Basic fields
    phone_number = models.CharField(max_length=15, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    
    # Fayda integration
    fayda_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    fayda_verified = models.BooleanField(default=False)
    fayda_verification_date = models.DateTimeField(null=True, blank=True)
    
    # eMedID (Public Health ID) - NEW
    emed_id = models.CharField(max_length=20, unique=True, null=True, blank=True, help_text="Public-facing health ID (e.g., EMD-8723)")
    emed_id_generated_at = models.DateTimeField(null=True, blank=True)
    emed_id_status = models.CharField(max_length=20, choices=[
        ('active', 'Active'),
        ('suspended', 'Suspended'),
        ('expired', 'Expired'),
        ('revoked', 'Revoked')
    ], default='active')
    
    # Authentication methods - NEW
    pin_hash = models.CharField(max_length=255, blank=True, help_text="Hashed 6-digit PIN for daily login")
    pin_set_at = models.DateTimeField(null=True, blank=True)
    pin_attempts = models.IntegerField(default=0, help_text="Failed PIN attempts counter")
    pin_locked_until = models.DateTimeField(null=True, blank=True)
    
    # Biometric data (encrypted)
    biometric_hash = models.CharField(max_length=255, blank=True)
    
    # Profile info
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    address = models.TextField(blank=True)
    emergency_contact = models.CharField(max_length=15, blank=True)
    
    # Consent and privacy
    data_consent = models.BooleanField(default=False)
    consent_date = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'users'
        verbose_name = _('User')
        verbose_name_plural = _('Users')
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.fayda_id})"
    
    # Role management methods
    def get_roles(self):
        """Get all active roles for the user"""
        return self.user_roles.filter(is_active=True)
    
    def get_primary_role(self):
        """Get the user's primary role"""
        return self.user_roles.filter(is_active=True, is_primary=True).first()
    
    def has_role(self, role):
        """Check if user has a specific role"""
        return self.user_roles.filter(role=role, is_active=True).exists()
    
    def get_role_count(self):
        """Get the number of active roles"""
        return self.user_roles.filter(is_active=True).count()
    
    def has_multiple_roles(self):
        """Check if user has multiple active roles"""
        return self.get_role_count() > 1
    
    # Permission methods
    def has_permission(self, permission_code):
        """Check if user has a specific permission"""
        if self.is_superuser or self.has_role(self.Role.ADMIN):
            return True
            
        # Check user-specific permissions first
        if self.user_permissions.filter(permission__code=permission_code, is_active=True).exists():
            return True
        
        # Check role-based permissions
        user_roles = self.get_roles()
        for user_role in user_roles:
            if user_role.role_permissions.filter(permission__code=permission_code, is_active=True).exists():
                return True
        
        return False
    
    def get_permissions(self):
        """Get all permissions for the user"""
        permissions = set()
        
        # Get user-specific permissions
        user_perms = self.user_permissions.filter(is_active=True)
        permissions.update([perm.permission.code for perm in user_perms])
        
        # Get role-based permissions
        user_roles = self.get_roles()
        for user_role in user_roles:
            role_perms = user_role.role_permissions.filter(is_active=True)
            permissions.update([perm.permission.code for perm in role_perms])
        
        return list(permissions)
    
    def can_access_resource(self, resource_type, resource_id=None, action='read'):
        """Check if user can access a specific resource"""
        permission_code = f"{resource_type}_{action}"
        
        # Basic permission check
        if not self.has_permission(permission_code):
            return False
        
        # Resource-specific checks
        if resource_type == 'patient_record':
            return self._can_access_patient_record(resource_id, action)
        elif resource_type == 'medical_record':
            return self._can_access_medical_record(resource_id, action)
        elif resource_type == 'appointment':
            return self._can_access_appointment(resource_id, action)
        
        return True
    
    def _can_access_patient_record(self, patient_id, action):
        """Check if user can access patient record"""
        from healthcare.models import Patient
        
        try:
            patient = Patient.objects.get(id=patient_id)
            
            # Patients can only access their own records
            if self.has_role('patient'):
                return patient.user == self
            
            # Healthcare providers can access patient records
            if self.has_role('doctor') or self.has_role('nurse'):
                return True
            
            # Admins can access all records
            if self.has_role('admin'):
                return True
            
            return False
        except Patient.DoesNotExist:
            return False
    
    def _can_access_medical_record(self, record_id, action):
        """Check if user can access medical record"""
        from healthcare.models import MedicalRecord
        
        try:
            record = MedicalRecord.objects.get(id=record_id)
            
            # Patients can only access their own records
            if self.has_role('patient'):
                return record.patient.user == self
            
            # Healthcare providers can access records they created or are assigned to
            if self.has_role('doctor') or self.has_role('nurse'):
                return record.created_by == self or record.patient.user == self
            
            # Admins can access all records
            if self.has_role('admin'):
                return True
            
            return False
        except MedicalRecord.DoesNotExist:
            return False
    
    def _can_access_appointment(self, appointment_id, action):
        """Check if user can access appointment"""
        from healthcare.models import Appointment
        
        try:
            appointment = Appointment.objects.get(id=appointment_id)
            
            # Patients can only access their own appointments
            if self.has_role('patient'):
                return appointment.patient.user == self
            
            # Healthcare providers can access appointments they're involved in
            if self.has_role('doctor') or self.has_role('nurse'):
                return appointment.doctor == self or appointment.patient.user == self
            
            # Admins can access all appointments
            if self.has_role('admin'):
                return True
            
            return False
        except Appointment.DoesNotExist:
            return False

class Permission(models.Model):
    """System permissions"""
    
    class Category(models.TextChoices):
        PATIENT = 'patient', _('Patient Management')
        MEDICAL = 'medical', _('Medical Records')
        APPOINTMENT = 'appointment', _('Appointments')
        PRESCRIPTION = 'prescription', _('Prescriptions')
        EMERGENCY = 'emergency', _('Emergency Services')
        ADMIN = 'admin', _('Administration')
        VERIFICATION = 'verification', _('Role Verification')
        AUDIT = 'audit', _('Audit & Compliance')
    
    class Action(models.TextChoices):
        CREATE = 'create', _('Create')
        READ = 'read', _('Read')
        UPDATE = 'update', _('Update')
        DELETE = 'delete', _('Delete')
        APPROVE = 'approve', _('Approve')
        REJECT = 'reject', _('Reject')
        EXPORT = 'export', _('Export')
        IMPORT = 'import', _('Import')
    
    # Permission details
    code = models.CharField(max_length=100, unique=True, help_text="Unique permission code (e.g., 'patient_record_read')")
    name = models.CharField(max_length=200, help_text="Human-readable permission name")
    description = models.TextField(help_text="Detailed description of the permission")
    category = models.CharField(max_length=20, choices=Category.choices)
    action = models.CharField(max_length=20, choices=Action.choices)
    resource = models.CharField(max_length=50, help_text="Resource this permission applies to (e.g., 'patient_record')")
    
    # Permission metadata
    is_system = models.BooleanField(default=False, help_text="System permission that cannot be modified")
    is_dangerous = models.BooleanField(default=False, help_text="Permission that requires special care")
    requires_verification = models.BooleanField(default=False, help_text="Requires verified role to use")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'permissions'
        ordering = ['category', 'resource', 'action']
        verbose_name = _('Permission')
        verbose_name_plural = _('Permissions')
    
    def __str__(self):
        return f"{self.name} ({self.code})"
    
    @classmethod
    def get_permission_code(cls, resource, action):
        """Generate permission code from resource and action"""
        return f"{resource}_{action}"

class RolePermission(models.Model):
    """Permissions assigned to roles"""
    
    role = models.CharField(max_length=20, choices=User.Role.choices)
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name='role_permissions')
    is_active = models.BooleanField(default=True, help_text="Whether this permission is currently active")
    
    # Assignment tracking
    assigned_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='role_permission_assignments_given'
    )
    assigned_date = models.DateTimeField(auto_now_add=True)
    assigned_reason = models.TextField(blank=True, help_text="Reason for permission assignment")
    
    class Meta:
        db_table = 'role_permissions'
        unique_together = ['role', 'permission']
        ordering = ['role', 'permission__category', 'permission__resource']
        verbose_name = _('Role Permission')
        verbose_name_plural = _('Role Permissions')
    
    def __str__(self):
        return f"{str(self.get_role_display())} - {self.permission.name}"

class UserPermission(models.Model):
    """Individual user permissions (overrides role permissions)"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='individual_permissions')
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name='user_permissions')
    is_active = models.BooleanField(default=True, help_text="Whether this permission is currently active")
    is_granted = models.BooleanField(default=True, help_text="True to grant, False to deny (override role permissions)")
    
    # Assignment tracking
    assigned_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='user_permission_assignments_given'
    )
    assigned_date = models.DateTimeField(auto_now_add=True)
    assigned_reason = models.TextField(blank=True, help_text="Reason for permission assignment")
    expiry_date = models.DateTimeField(null=True, blank=True, help_text="When this permission expires")
    
    class Meta:
        db_table = 'user_permissions'
        unique_together = ['user', 'permission']
        ordering = ['user', 'permission__category', 'permission__resource']
        verbose_name = _('User Permission')
        verbose_name_plural = _('User Permissions')
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.permission.name} ({'Grant' if self.is_granted else 'Deny'})"
    
    def is_expired(self):
        """Check if permission has expired"""
        if not self.expiry_date:
            return False
        from django.utils import timezone
        return timezone.now() > self.expiry_date

class UserRole(models.Model):
    """User can have multiple roles - Many-to-Many relationship"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
    role = models.CharField(max_length=20, choices=User.Role.choices)
    is_primary = models.BooleanField(default=False, help_text="Primary role for default selection")
    is_active = models.BooleanField(default=True, help_text="Whether this role is currently active")
    
    # Role assignment tracking
    assigned_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='role_assignments_given'
    )
    assigned_date = models.DateTimeField(auto_now_add=True)
    assigned_reason = models.TextField(blank=True, help_text="Reason for role assignment")
    
    # Role verification
    is_verified = models.BooleanField(default=False, help_text="Whether this role has been verified")
    verified_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='role_verifications_given'
    )
    verified_date = models.DateTimeField(null=True, blank=True)
    verification_notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'user_roles'
        unique_together = ['user', 'role']  # Prevent duplicate roles per user
        ordering = ['-is_primary', '-assigned_date']
        verbose_name = _('User Role')
        verbose_name_plural = _('User Roles')
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {str(self.get_role_display())}"
    
    def save(self, *args, **kwargs):
        # Ensure only one primary role per user
        if self.is_primary:
            UserRole.objects.filter(user=self.user, is_primary=True).update(is_primary=False)
        super().save(*args, **kwargs)
    
    def get_role_display(self):
        """Get human-readable role name"""
        choices_dict = dict(User.Role.choices)
        role_display = choices_dict.get(self.role, self.role)
        # Ensure we return a string, not a translation proxy
        return str(role_display)
    
    def get_permissions(self):
        """Get all permissions for this role"""
        return self.role_permissions.filter(is_active=True)

class RoleVerificationRequest(models.Model):
    """Model for tracking role verification requests"""
    
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending Review')
        APPROVED = 'approved', _('Approved')
        REJECTED = 'rejected', _('Rejected')
        CANCELLED = 'cancelled', _('Cancelled')
    
    class RequestType(models.TextChoices):
        NEW_ROLE = 'new_role', _('New Role Request')
        ROLE_UPGRADE = 'role_upgrade', _('Role Upgrade')
        ROLE_REACTIVATION = 'role_reactivation', _('Role Reactivation')
    
    # Request details
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='verification_requests')
    requested_role = models.CharField(max_length=20, choices=User.Role.choices)
    request_type = models.CharField(max_length=20, choices=RequestType.choices, default=RequestType.NEW_ROLE)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    
    # Request information
    reason = models.TextField(help_text="Reason for requesting this role")
    additional_info = models.JSONField(default=dict, blank=True, help_text="Additional information provided by user")
    
    # Admin review
    reviewed_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='verification_reviews_given'
    )
    review_date = models.DateTimeField(null=True, blank=True)
    admin_notes = models.TextField(blank=True, help_text="Admin notes during review")
    rejection_reason = models.TextField(blank=True, help_text="Reason for rejection if applicable")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'role_verification_requests'
        ordering = ['-created_at']
        verbose_name = _('Role Verification Request')
        verbose_name_plural = _('Role Verification Requests')
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {str(self.get_requested_role_display())} ({self.status})"
    
    def get_requested_role_display(self):
        """Get human-readable role name"""
        choices_dict = dict(User.Role.choices)
        role_display = choices_dict.get(self.requested_role, self.requested_role)
        # Ensure we return a string, not a translation proxy
        return str(role_display)
    
    def get_status_display(self):
        """Get human-readable status"""
        choices_dict = dict(self.Status.choices)
        status_display = choices_dict.get(self.status, self.status)
        # Ensure we return a string, not a translation proxy
        return str(status_display)

class RoleVerificationDocument(models.Model):
    """Model for storing verification documents"""
    
    class DocumentType(models.TextChoices):
        MEDICAL_LICENSE = 'medical_license', _('Medical License')
        NURSING_LICENSE = 'nursing_license', _('Nursing License')
        SPECIALIZATION_CERTIFICATE = 'specialization_certificate', _('Specialization Certificate')
        DEPARTMENT_APPROVAL = 'department_approval', _('Department Approval')
        ORGANIZATION_APPROVAL = 'organization_approval', _('Organization Approval')
        SECURITY_CLEARANCE = 'security_clearance', _('Security Clearance')
        ID_DOCUMENT = 'id_document', _('ID Document')
        OTHER = 'other', _('Other')
    
    # Document details
    verification_request = models.ForeignKey(
        RoleVerificationRequest, 
        on_delete=models.CASCADE, 
        related_name='documents'
    )
    document_type = models.CharField(max_length=30, choices=DocumentType.choices)
    document_name = models.CharField(max_length=255)
    document_file = models.FileField(upload_to='verification_documents/')
    
    # Document metadata
    file_size = models.IntegerField(help_text="File size in bytes")
    file_type = models.CharField(max_length=50, help_text="MIME type of the file")
    is_verified = models.BooleanField(default=False, help_text="Whether this document has been verified")
    
    # Verification details
    verified_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='document_verifications_given'
    )
    verification_date = models.DateTimeField(null=True, blank=True)
    verification_notes = models.TextField(blank=True)
    
    # Timestamps
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'role_verification_documents'
        ordering = ['-uploaded_at']
        verbose_name = _('Role Verification Document')
        verbose_name_plural = _('Role Verification Documents')
    
    def __str__(self):
        return f"{self.verification_request.user.get_full_name()} - {self.document_name}"
    
    def get_document_type_display(self):
        """Get human-readable document type"""
        choices_dict = dict(self.DocumentType.choices)
        doc_type_display = choices_dict.get(self.document_type, self.document_type)
        # Ensure we return a string, not a translation proxy
        return str(doc_type_display)

class FaydaVerification(models.Model):
    """Track Fayda ID verification attempts"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fayda_verifications')
    fayda_id = models.CharField(max_length=50)
    verification_method = models.CharField(max_length=20)  # biometric, id_number, oidc
    verification_status = models.CharField(max_length=20)  # pending, success, failed
    verification_data = models.JSONField(default=dict)  # Store verification response
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'fayda_verifications'
        ordering = ['-created_at']

class UserSession(models.Model):
    """Track user sessions for audit purposes"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    session_id = models.CharField(max_length=100, unique=True)
    login_method = models.CharField(max_length=20)  # fayda, password, biometric
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    login_time = models.DateTimeField(auto_now_add=True)
    logout_time = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'user_sessions'
        ordering = ['-login_time']

class AuditLog(models.Model):
    """Comprehensive audit trail for all system activities"""
    
    class Action(models.TextChoices):
        # User actions
        LOGIN = 'login', _('Login')
        LOGOUT = 'logout', _('Logout')
        REGISTER = 'register', _('Register')
        PASSWORD_CHANGE = 'password_change', _('Password Change')
        PROFILE_UPDATE = 'profile_update', _('Profile Update')
        
        # Role actions
        ROLE_ASSIGN = 'role_assign', _('Role Assignment')
        ROLE_REMOVE = 'role_remove', _('Role Removal')
        ROLE_VERIFY = 'role_verify', _('Role Verification')
        
        # Permission actions
        PERMISSION_GRANT = 'permission_grant', _('Permission Grant')
        PERMISSION_REVOKE = 'permission_revoke', _('Permission Revoke')
        
        # Data actions
        CREATE = 'create', _('Create')
        READ = 'read', _('Read')
        UPDATE = 'update', _('Update')
        DELETE = 'delete', _('Delete')
        EXPORT = 'export', _('Export')
        IMPORT = 'import', _('Import')
        
        # Verification actions
        VERIFICATION_REQUEST = 'verification_request', _('Verification Request')
        VERIFICATION_APPROVE = 'verification_approve', _('Verification Approve')
        VERIFICATION_REJECT = 'verification_reject', _('Verification Reject')
        
        # System actions
        SYSTEM_CONFIG = 'system_config', _('System Configuration')
        BACKUP = 'backup', _('Backup')
        RESTORE = 'restore', _('Restore')
        
        # Security actions
        SUSPICIOUS_ACTIVITY = 'suspicious_activity', _('Suspicious Activity')
        SECURITY_ALERT = 'security_alert', _('Security Alert')
        ACCESS_DENIED = 'access_denied', _('Access Denied')
    
    class Severity(models.TextChoices):
        LOW = 'low', _('Low')
        MEDIUM = 'medium', _('Medium')
        HIGH = 'high', _('High')
        CRITICAL = 'critical', _('Critical')
    
    # Audit details
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='audit_logs')
    action = models.CharField(max_length=30, choices=Action.choices)
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.LOW)
    
    # Resource information
    resource_type = models.CharField(max_length=50, blank=True, help_text="Type of resource accessed (e.g., 'patient_record')")
    resource_id = models.CharField(max_length=50, blank=True, help_text="ID of the resource accessed")
    resource_name = models.CharField(max_length=200, blank=True, help_text="Human-readable resource name")
    
    # Request details
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    request_method = models.CharField(max_length=10, blank=True)
    request_path = models.CharField(max_length=500, blank=True)
    request_data = models.JSONField(default=dict, blank=True, help_text="Request data (sanitized)")
    
    # Response details
    response_status = models.IntegerField(null=True, blank=True)
    response_data = models.JSONField(default=dict, blank=True, help_text="Response data (sanitized)")
    
    # Additional context
    description = models.TextField(blank=True, help_text="Human-readable description of the action")
    metadata = models.JSONField(default=dict, blank=True, help_text="Additional metadata")
    
    # Timestamps
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'audit_logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['action', 'timestamp']),
            models.Index(fields=['resource_type', 'resource_id']),
            models.Index(fields=['severity', 'timestamp']),
        ]
        verbose_name = _('Audit Log')
        verbose_name_plural = _('Audit Logs')
    
    def __str__(self):
        return f"{self.user.username if self.user else 'System'} - {self.action} - {self.timestamp}"

class DataAccessLog(models.Model):
    """Specialized log for data access activities (HIPAA compliance)"""
    
    class AccessType(models.TextChoices):
        VIEW = 'view', _('View')
        CREATE = 'create', _('Create')
        MODIFY = 'modify', _('Modify')
        DELETE = 'delete', _('Delete')
        EXPORT = 'export', _('Export')
        PRINT = 'print', _('Print')
        SHARE = 'share', _('Share')
    
    class DataType(models.TextChoices):
        PATIENT_RECORD = 'patient_record', _('Patient Record')
        MEDICAL_RECORD = 'medical_record', _('Medical Record')
        APPOINTMENT = 'appointment', _('Appointment')
        PRESCRIPTION = 'prescription', _('Prescription')
        LAB_RESULT = 'lab_result', _('Lab Result')
        VITAL_SIGN = 'vital_sign', _('Vital Sign')
        EMERGENCY_PLAN = 'emergency_plan', _('Emergency Plan')
        CONSENT_FORM = 'consent_form', _('Consent Form')
    
    # Access details
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='data_access_logs')
    access_type = models.CharField(max_length=20, choices=AccessType.choices)
    data_type = models.CharField(max_length=30, choices=DataType.choices)
    
    # Patient information (for HIPAA compliance)
    patient_id = models.CharField(max_length=50, blank=True, help_text="Patient identifier")
    patient_name = models.CharField(max_length=200, blank=True, help_text="Patient name (for reporting)")
    
    # Resource details
    resource_id = models.CharField(max_length=50, blank=True)
    resource_summary = models.TextField(blank=True, help_text="Brief description of what was accessed")
    
    # Access context
    purpose = models.CharField(max_length=200, blank=True, help_text="Purpose of access (treatment, payment, operations)")
    clinical_justification = models.TextField(blank=True, help_text="Clinical justification for access")
    
    # Technical details
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    session_id = models.CharField(max_length=100, blank=True)
    
    # Timestamps
    access_time = models.DateTimeField(auto_now_add=True)
    duration_seconds = models.IntegerField(null=True, blank=True, help_text="Duration of access in seconds")
    
    class Meta:
        db_table = 'data_access_logs'
        ordering = ['-access_time']
        indexes = [
            models.Index(fields=['user', 'access_time']),
            models.Index(fields=['patient_id', 'access_time']),
            models.Index(fields=['data_type', 'access_time']),
            models.Index(fields=['access_type', 'access_time']),
        ]
        verbose_name = _('Data Access Log')
        verbose_name_plural = _('Data Access Logs')
    
    def __str__(self):
        return f"{self.user.username} - {self.access_type} {self.data_type} - {self.access_time}"

class ConsentLog(models.Model):
    """Log for consent management activities"""
    
    class ConsentType(models.TextChoices):
        DATA_PROCESSING = 'data_processing', _('Data Processing')
        DATA_SHARING = 'data_sharing', _('Data Sharing')
        TREATMENT = 'treatment', _('Treatment')
        RESEARCH = 'research', _('Research')
        MARKETING = 'marketing', _('Marketing')
        EMERGENCY = 'emergency', _('Emergency')
    
    class ConsentAction(models.TextChoices):
        GRANTED = 'granted', _('Granted')
        WITHDRAWN = 'withdrawn', _('Withdrawn')
        MODIFIED = 'modified', _('Modified')
        EXPIRED = 'expired', _('Expired')
        RENEWED = 'renewed', _('Renewed')
    
    # Consent details
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='consent_logs')
    consent_type = models.CharField(max_length=30, choices=ConsentType.choices)
    consent_action = models.CharField(max_length=20, choices=ConsentAction.choices)
    
    # Consent information
    consent_id = models.CharField(max_length=100, blank=True, help_text="Unique consent identifier")
    consent_version = models.CharField(max_length=20, blank=True, help_text="Version of consent document")
    
    # Patient information
    patient_id = models.CharField(max_length=50, blank=True)
    patient_name = models.CharField(max_length=200, blank=True)
    
    # Consent details
    consent_text = models.TextField(blank=True, help_text="Text of the consent")
    consent_document = models.FileField(upload_to='consent_documents/', null=True, blank=True)
    
    # Validity
    valid_from = models.DateTimeField(null=True, blank=True)
    valid_until = models.DateTimeField(null=True, blank=True)
    
    # Witness information
    witnessed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='witnessed_consents')
    witness_notes = models.TextField(blank=True)
    
    # Technical details
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    signature_method = models.CharField(max_length=50, blank=True, help_text="Method used for consent (digital, biometric, etc.)")
    
    # Timestamps
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'consent_logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['patient_id', 'timestamp']),
            models.Index(fields=['consent_type', 'timestamp']),
            models.Index(fields=['consent_action', 'timestamp']),
        ]
        verbose_name = _('Consent Log')
        verbose_name_plural = _('Consent Logs')
    
    def __str__(self):
        return f"{self.user.username} - {self.consent_type} {self.consent_action} - {self.timestamp}"

class ComplianceReport(models.Model):
    """Generated compliance reports for regulatory requirements"""
    
    class ReportType(models.TextChoices):
        HIPAA_AUDIT = 'hipaa_audit', _('HIPAA Audit')
        ACCESS_REVIEW = 'access_review', _('Access Review')
        CONSENT_REVIEW = 'consent_review', _('Consent Review')
        SECURITY_AUDIT = 'security_audit', _('Security Audit')
        DATA_BREACH = 'data_breach', _('Data Breach')
        COMPLIANCE_SUMMARY = 'compliance_summary', _('Compliance Summary')
    
    class ReportStatus(models.TextChoices):
        DRAFT = 'draft', _('Draft')
        GENERATED = 'generated', _('Generated')
        REVIEWED = 'reviewed', _('Reviewed')
        APPROVED = 'approved', _('Approved')
        ARCHIVED = 'archived', _('Archived')
    
    # Report details
    report_type = models.CharField(max_length=30, choices=ReportType.choices)
    status = models.CharField(max_length=20, choices=ReportStatus.choices, default=ReportStatus.DRAFT)
    
    # Report information
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    report_period_start = models.DateTimeField()
    report_period_end = models.DateTimeField()
    
    # Generated report
    report_file = models.FileField(upload_to='compliance_reports/', null=True, blank=True)
    report_data = models.JSONField(default=dict, blank=True, help_text="Report data in JSON format")
    
    # Generation details
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='generated_reports')
    generated_at = models.DateTimeField(auto_now_add=True)
    
    # Review details
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_reports')
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_notes = models.TextField(blank=True)
    
    # Approval details
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_reports')
    approved_at = models.DateTimeField(null=True, blank=True)
    approval_notes = models.TextField(blank=True)
    
    # Metadata
    tags = models.JSONField(default=list, blank=True, help_text="Tags for categorizing reports")
    metadata = models.JSONField(default=dict, blank=True, help_text="Additional metadata")
    
    class Meta:
        db_table = 'compliance_reports'
        ordering = ['-generated_at']
        indexes = [
            models.Index(fields=['report_type', 'generated_at']),
            models.Index(fields=['status', 'generated_at']),
            models.Index(fields=['generated_by', 'generated_at']),
        ]
        verbose_name = _('Compliance Report')
        verbose_name_plural = _('Compliance Reports')
    
    def __str__(self):
        return f"{self.title} - {self.report_type} - {self.generated_at}"

# NEW MODELS FOR ACCESS TOKEN MANAGEMENT

class AccessToken(models.Model):
    """Temporary access tokens for consent-based data sharing"""
    
    class TokenType(models.TextChoices):
        CONSENT_GRANT = 'consent_grant', _('Consent Grant')
        EMERGENCY_ACCESS = 'emergency_access', _('Emergency Access')
        KIOSK_ACCESS = 'kiosk_access', _('Kiosk Access')
        TEMPORARY_ACCESS = 'temporary_access', _('Temporary Access')
        QR_CODE_ACCESS = 'qr_code_access', _('QR Code Access')
    
    class TokenStatus(models.TextChoices):
        ACTIVE = 'active', _('Active')
        USED = 'used', _('Used')
        EXPIRED = 'expired', _('Expired')
        REVOKED = 'revoked', _('Revoked')
    
    # Token identification
    token_id = models.CharField(max_length=100, unique=True, help_text="Unique token identifier")
    token_type = models.CharField(max_length=20, choices=TokenType.choices)
    status = models.CharField(max_length=20, choices=TokenStatus.choices, default=TokenStatus.ACTIVE)
    
    # Token details
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='access_tokens_received')
    granted_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='access_tokens_granted')
    granted_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='access_tokens_received_as_provider')
    
    # Access scope
    facility = models.ForeignKey('healthcare.HealthcareFacility', on_delete=models.CASCADE, null=True, blank=True)
    access_scope = models.JSONField(default=dict, help_text="What data can be accessed with this token")
    permissions = models.JSONField(default=list, help_text="List of permissions granted")
    
    # Validity
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='tokens_revoked')
    
    # Usage tracking
    usage_count = models.IntegerField(default=0)
    last_used_at = models.DateTimeField(null=True, blank=True)
    last_used_ip = models.GenericIPAddressField(null=True, blank=True)
    
    # Metadata
    purpose = models.CharField(max_length=200, blank=True, help_text="Purpose of access")
    clinical_justification = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'access_tokens'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['token_id']),
            models.Index(fields=['patient', 'status']),
            models.Index(fields=['token_type', 'status']),
            models.Index(fields=['expires_at']),
        ]
        verbose_name = _('Access Token')
        verbose_name_plural = _('Access Tokens')
    
    def __str__(self):
        return f"{self.token_id} - {str(self.get_token_type_display())} - {self.patient.username}"
    
    def is_valid(self):
        """Check if token is still valid"""
        from django.utils import timezone
        return (
            self.status == self.TokenStatus.ACTIVE and
            timezone.now() < self.expires_at
        )
    
    def use_token(self, user=None, ip_address=None):
        """Mark token as used"""
        from django.utils import timezone
        self.status = self.TokenStatus.USED
        self.used_at = timezone.now()
        self.usage_count += 1
        self.last_used_at = timezone.now()
        if ip_address:
            self.last_used_ip = ip_address
        self.save()
    
    def revoke_token(self, revoked_by=None, reason=""):
        """Revoke the token"""
        from django.utils import timezone
        self.status = self.TokenStatus.REVOKED
        self.revoked_at = timezone.now()
        if revoked_by:
            self.revoked_by = revoked_by
        if reason:
            self.notes = f"Revoked: {reason}"
        self.save()

class QRCodeAccess(models.Model):
    """QR code-based access tokens for quick patient data access"""
    
    class QRType(models.TextChoices):
        EMERGENCY_INFO = 'emergency_info', _('Emergency Information')
        MEDICAL_SUMMARY = 'medical_summary', _('Medical Summary')
        PRESCRIPTION_VERIFICATION = 'prescription_verification', _('Prescription Verification')
        APPOINTMENT_ACCESS = 'appointment_access', _('Appointment Access')
        FULL_RECORD_ACCESS = 'full_record_access', _('Full Record Access')
    
    # QR code details
    qr_id = models.CharField(max_length=100, unique=True, help_text="Unique QR code identifier")
    qr_type = models.CharField(max_length=30, choices=QRType.choices)
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='qr_codes')
    
    # Access token link
    access_token = models.ForeignKey(AccessToken, on_delete=models.CASCADE, related_name='qr_codes')
    
    # QR code data
    qr_data = models.TextField(help_text="QR code data (URL or encoded data)")
    qr_image_path = models.CharField(max_length=255, blank=True, help_text="Path to generated QR image")
    
    # Usage tracking
    scan_count = models.IntegerField(default=0)
    last_scanned_at = models.DateTimeField(null=True, blank=True)
    last_scanned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='qr_scans_performed')
    
    # Validity
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'qr_code_access'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['qr_id']),
            models.Index(fields=['patient', 'is_active']),
            models.Index(fields=['qr_type', 'is_active']),
        ]
        verbose_name = _('QR Code Access')
        verbose_name_plural = _('QR Code Access')
    
    def __str__(self):
        return f"{self.qr_id} - {str(self.get_qr_type_display())} - {self.patient.username}"
    
    def is_valid(self):
        """Check if QR code is still valid"""
        from django.utils import timezone
        return (
            self.is_active and
            timezone.now() < self.expires_at and
            self.access_token.is_valid()
        )
    
    def scan_qr(self, scanned_by=None):
        """Record QR code scan"""
        from django.utils import timezone
        self.scan_count += 1
        self.last_scanned_at = timezone.now()
        if scanned_by:
            self.last_scanned_by = scanned_by
        self.save()

class OfflineAccessToken(models.Model):
    """Offline access tokens for health workers in rural areas"""
    
    class OfflineScope(models.TextChoices):
        READ_ONLY = 'read_only', _('Read Only')
        LIMITED_WRITE = 'limited_write', _('Limited Write')
        FULL_ACCESS = 'full_access', _('Full Access')
        EMERGENCY_ONLY = 'emergency_only', _('Emergency Only')
    
    # Token details
    token_id = models.CharField(max_length=100, unique=True)
    health_worker = models.ForeignKey(User, on_delete=models.CASCADE, related_name='offline_tokens')
    facility = models.ForeignKey('healthcare.HealthcareFacility', on_delete=models.CASCADE)
    
    # Access scope
    offline_scope = models.CharField(max_length=20, choices=OfflineScope.choices)
    allowed_patients = models.JSONField(default=list, help_text="List of patient IDs this token can access")
    allowed_actions = models.JSONField(default=list, help_text="List of allowed actions")
    
    # Validity
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    last_sync_at = models.DateTimeField(null=True, blank=True)
    
    # Usage tracking
    is_active = models.BooleanField(default=True)
    usage_count = models.IntegerField(default=0)
    last_used_at = models.DateTimeField(null=True, blank=True)
    
    # Sync data
    pending_changes = models.JSONField(default=list, help_text="Changes made offline that need to be synced")
    sync_status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending Sync'),
        ('syncing', 'Syncing'),
        ('synced', 'Synced'),
        ('failed', 'Sync Failed')
    ], default='pending')
    
    class Meta:
        db_table = 'offline_access_tokens'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['token_id']),
            models.Index(fields=['health_worker', 'is_active']),
            models.Index(fields=['facility', 'is_active']),
        ]
        verbose_name = _('Offline Access Token')
        verbose_name_plural = _('Offline Access Tokens')
    
    def __str__(self):
        return f"{self.token_id} - {self.health_worker.username} - {self.facility.name}"
    
    def is_valid(self):
        """Check if offline token is still valid"""
        from django.utils import timezone
        return (
            self.is_active and
            timezone.now() < self.expires_at
        )
    
    def can_access_patient(self, patient_id):
        """Check if token can access specific patient"""
        return patient_id in self.allowed_patients
    
    def can_perform_action(self, action):
        """Check if token can perform specific action"""
        return action in self.allowed_actions

class EmergencyAccessLog(models.Model):
    """Log for emergency access to patient data"""
    
    class EmergencyType(models.TextChoices):
        MEDICAL_EMERGENCY = 'medical_emergency', _('Medical Emergency')
        TRAUMA = 'trauma', _('Trauma')
        CARDIAC_ARREST = 'cardiac_arrest', _('Cardiac Arrest')
        RESPIRATORY_DISTRESS = 'respiratory_distress', _('Respiratory Distress')
        UNCONSCIOUS = 'unconscious', _('Unconscious')
        OTHER = 'other', _('Other')
    
    # Emergency details
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='emergency_access_logs')
    accessed_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='emergency_accesses_performed')
    facility = models.ForeignKey('healthcare.HealthcareFacility', on_delete=models.CASCADE, null=True, blank=True)
    
    # Emergency information
    emergency_type = models.CharField(max_length=30, choices=EmergencyType.choices)
    emergency_description = models.TextField()
    clinical_justification = models.TextField()
    
    # Access details
    access_token = models.ForeignKey(AccessToken, on_delete=models.SET_NULL, null=True, blank=True)
    data_accessed = models.JSONField(default=list, help_text="Types of data accessed")
    access_duration = models.IntegerField(null=True, blank=True, help_text="Duration of access in seconds")
    
    # Location and context
    access_location = models.CharField(max_length=200, blank=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    
    # Timestamps
    access_time = models.DateTimeField(auto_now_add=True)
    access_ended_at = models.DateTimeField(null=True, blank=True)
    
    # Follow-up
    requires_follow_up = models.BooleanField(default=False)
    follow_up_notes = models.TextField(blank=True)
    follow_up_completed = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'emergency_access_logs'
        ordering = ['-access_time']
        indexes = [
            models.Index(fields=['patient', 'access_time']),
            models.Index(fields=['accessed_by', 'access_time']),
            models.Index(fields=['emergency_type', 'access_time']),
        ]
        verbose_name = _('Emergency Access Log')
        verbose_name_plural = _('Emergency Access Logs')
    
    def __str__(self):
        return f"{self.patient.username} - {str(self.get_emergency_type_display())} - {self.access_time}"
    
    def end_access(self):
        """Mark emergency access as ended"""
        from django.utils import timezone
        self.access_ended_at = timezone.now()
        if self.access_time:
            self.access_duration = int((self.access_ended_at - self.access_time).total_seconds())
        self.save()

class RecordAccessRequest(models.Model):
    """Model for tracking OTP-based record access requests"""
    provider = models.ForeignKey(User, on_delete=models.CASCADE, related_name='access_requests_made')
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='access_requests_received')
    otp_hash = models.CharField(max_length=256)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('Record Access Request')
        verbose_name_plural = _('Record Access Requests')

    def __str__(self):
        return f"Request from {self.provider.username} to {self.patient.username} at {self.created_at}"

    def is_valid(self):
        """Check if the OTP request is still valid (not used and not expired)."""
        from django.utils import timezone
        return not self.is_used and timezone.now() < self.expires_at