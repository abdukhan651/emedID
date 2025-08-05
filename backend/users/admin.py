from django.contrib import admin
from django.contrib.auth.models import Permission as DjangoPermission
from django.contrib.auth.forms import UserCreationForm
from django import forms
from .models import User, UserRole, FaydaVerification, UserSession, RoleVerificationRequest, RoleVerificationDocument, Permission as CustomPermission, RolePermission, UserPermission, AuditLog, DataAccessLog, ConsentLog, ComplianceReport

class UserChangeForm(forms.ModelForm):
    """Custom form for updating existing users"""
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'is_active', 'is_staff', 'is_superuser', 'groups', 'fayda_id',  'fayda_verified', 'fayda_verification_date', 'biometric_hash', 'phone_number', 'date_of_birth', 'profile_picture', 'address', 'emergency_contact', 'data_consent', 'consent_date')
        # Note: password field is excluded for updates since users authenticate via OIDC
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make password field optional for updates
        if self.instance and self.instance.pk:
            # This is an update, password is not required
            pass

class UserRoleInline(admin.TabularInline):
    """Inline admin for UserRole"""
    model = UserRole
    fk_name = 'user'  # Specify which foreign key to use
    extra = 1
    fields = ('role', 'is_primary', 'is_active', 'is_verified', 'assigned_date')
    readonly_fields = ('assigned_date',)

class UserPermissionInline(admin.TabularInline):
    """Inline admin for UserPermission"""
    model = UserPermission
    fk_name = 'user'
    extra = 1
    fields = ('permission', 'is_active', 'is_granted', 'expiry_date', 'assigned_date')
    readonly_fields = ('assigned_date',)

class UserAdmin(admin.ModelAdmin):
    """Custom User admin with role and permission management"""
    model = User
    form = UserChangeForm  # Use UserChangeForm for updates
    add_form = UserCreationForm  # Keep UserCreationForm for new users
    inlines = [UserRoleInline, UserPermissionInline]
    list_display = ('username', 'email', 'get_full_name', 'fayda_id','is_active')
    list_filter = ('is_active', 'fayda_verified', 'data_consent')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'fayda_id')
    ordering = ('username',)
    
    fieldsets = (
        (None, {'fields': ('username',)}),  # Remove password field for updates
        ('Personal info', {'fields': ('first_name', 'last_name', 'email', 'emed_id')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
        ('Fayda Integration', {
            'fields': ('fayda_id', 'fayda_verified', 'fayda_verification_date', 'biometric_hash')
        }),
        ('Profile Information', {
            'fields': ('phone_number', 'date_of_birth', 'profile_picture', 'address', 'emergency_contact')
        }),
        ('Consent & Privacy', {
            'fields': ('data_consent', 'consent_date')
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2'),
        }),
    )
    
    def get_roles_display(self, obj):
        """Display user roles in admin list"""
        roles = obj.get_roles()
        if not roles:
            return "No roles"
        role_names = [role.get_role_display() for role in roles]
        return ", ".join(role_names)
    get_roles_display.short_description = 'Roles'
    
    def get_permissions_count(self, obj):
        """Display permission count in admin list"""
        return len(obj.get_permissions())
    get_permissions_count.short_description = 'Permissions'
    
    def get_form(self, request, obj=None, **kwargs):
        """Use different forms for create vs update"""
        defaults = {}
        if obj is None:
            # Creating a new user - use UserCreationForm
            defaults['form'] = self.add_form
        else:
            # Updating existing user - use UserChangeForm
            defaults['form'] = self.form
        defaults.update(kwargs)
        return super().get_form(request, obj, **defaults)
    
    def save_model(self, request, obj, form, change):
        """Save the user model"""
        if not change:  # Creating a new user
            # Only set password for new users
            if hasattr(form, 'cleaned_data') and 'password1' in form.cleaned_data:
                obj.set_password(form.cleaned_data['password1'])
        # For updates, just save normally (no password change needed)
        super().save_model(request, obj, form, change)

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Admin for AuditLog model"""
    list_display = ('user', 'action', 'severity', 'resource_type', 'resource_id', 'ip_address', 'timestamp')
    list_filter = ('action', 'severity', 'resource_type', 'timestamp')
    search_fields = ('user__username', 'user__email', 'description', 'ip_address', 'resource_name')
    readonly_fields = ('timestamp', 'ip_address', 'user_agent', 'request_method', 'request_path')
    ordering = ('-timestamp',)
    
    fieldsets = (
        ('Audit Information', {
            'fields': ('user', 'action', 'severity', 'description')
        }),
        ('Resource Information', {
            'fields': ('resource_type', 'resource_id', 'resource_name')
        }),
        ('Request Details', {
            'fields': ('ip_address', 'user_agent', 'request_method', 'request_path', 'request_data')
        }),
        ('Response Details', {
            'fields': ('response_status', 'response_data')
        }),
        ('Additional Information', {
            'fields': ('metadata', 'timestamp'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['export_audit_logs', 'mark_as_reviewed']
    
    def export_audit_logs(self, request, queryset):
        """Export selected audit logs"""
        # This would implement CSV/Excel export
        self.message_user(request, f"Export functionality for {queryset.count()} audit logs")
    export_audit_logs.short_description = "Export selected audit logs"
    
    def mark_as_reviewed(self, request, queryset):
        """Mark audit logs as reviewed"""
        updated = queryset.update(metadata=models.F('metadata') + {'reviewed': True})
        self.message_user(request, f"Marked {updated} audit logs as reviewed")
    mark_as_reviewed.short_description = "Mark as reviewed"

@admin.register(DataAccessLog)
class DataAccessLogAdmin(admin.ModelAdmin):
    """Admin for DataAccessLog model"""
    list_display = ('user', 'access_type', 'data_type', 'patient_id', 'patient_name', 'ip_address', 'access_time')
    list_filter = ('access_type', 'data_type', 'access_time')
    search_fields = ('user__username', 'patient_id', 'patient_name', 'ip_address', 'resource_summary')
    readonly_fields = ('access_time', 'ip_address', 'user_agent', 'session_id')
    ordering = ('-access_time',)
    
    fieldsets = (
        ('Access Information', {
            'fields': ('user', 'access_type', 'data_type', 'purpose', 'clinical_justification')
        }),
        ('Patient Information', {
            'fields': ('patient_id', 'patient_name')
        }),
        ('Resource Details', {
            'fields': ('resource_id', 'resource_summary')
        }),
        ('Technical Details', {
            'fields': ('ip_address', 'user_agent', 'session_id', 'duration_seconds', 'access_time')
        }),
    )
    
    actions = ['export_data_access_logs']
    
    def export_data_access_logs(self, request, queryset):
        """Export selected data access logs"""
        self.message_user(request, f"Export functionality for {queryset.count()} data access logs")
    export_data_access_logs.short_description = "Export selected data access logs"

@admin.register(ConsentLog)
class ConsentLogAdmin(admin.ModelAdmin):
    """Admin for ConsentLog model"""
    list_display = ('user', 'consent_type', 'consent_action', 'patient_id', 'patient_name', 'signature_method', 'timestamp')
    list_filter = ('consent_type', 'consent_action', 'signature_method', 'timestamp')
    search_fields = ('user__username', 'patient_id', 'patient_name', 'consent_id', 'consent_text')
    readonly_fields = ('timestamp', 'ip_address', 'user_agent')
    ordering = ('-timestamp',)
    
    fieldsets = (
        ('Consent Information', {
            'fields': ('user', 'consent_type', 'consent_action', 'consent_id', 'consent_version')
        }),
        ('Patient Information', {
            'fields': ('patient_id', 'patient_name')
        }),
        ('Consent Details', {
            'fields': ('consent_text', 'consent_document', 'valid_from', 'valid_until')
        }),
        ('Witness Information', {
            'fields': ('witnessed_by', 'witness_notes', 'signature_method')
        }),
        ('Technical Details', {
            'fields': ('ip_address', 'user_agent', 'timestamp')
        }),
    )
    
    actions = ['export_consent_logs', 'mark_expired_consents']
    
    def export_consent_logs(self, request, queryset):
        """Export selected consent logs"""
        self.message_user(request, f"Export functionality for {queryset.count()} consent logs")
    export_consent_logs.short_description = "Export selected consent logs"
    
    def mark_expired_consents(self, request, queryset):
        """Mark expired consents"""
        from django.utils import timezone
        expired_count = queryset.filter(
            consent_action='granted',
            valid_until__lt=timezone.now()
        ).update(consent_action='expired')
        self.message_user(request, f"Marked {expired_count} consents as expired")
    mark_expired_consents.short_description = "Mark expired consents"

@admin.register(ComplianceReport)
class ComplianceReportAdmin(admin.ModelAdmin):
    """Admin for ComplianceReport model"""
    list_display = ('title', 'report_type', 'status', 'generated_by', 'generated_at', 'report_period_start', 'report_period_end')
    list_filter = ('report_type', 'status', 'generated_at')
    search_fields = ('title', 'description', 'generated_by__username', 'tags')
    readonly_fields = ('generated_at', 'reviewed_at', 'approved_at')
    ordering = ('-generated_at',)
    
    fieldsets = (
        ('Report Information', {
            'fields': ('report_type', 'title', 'description', 'status')
        }),
        ('Report Period', {
            'fields': ('report_period_start', 'report_period_end')
        }),
        ('Generation Details', {
            'fields': ('generated_by', 'generated_at', 'report_file', 'report_data')
        }),
        ('Review Process', {
            'fields': ('reviewed_by', 'reviewed_at', 'review_notes')
        }),
        ('Approval Process', {
            'fields': ('approved_by', 'approved_at', 'approval_notes')
        }),
        ('Metadata', {
            'fields': ('tags', 'metadata'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_reports', 'archive_reports', 'regenerate_reports']
    
    def approve_reports(self, request, queryset):
        """Approve selected reports"""
        approved_count = 0
        for report in queryset.filter(status='reviewed'):
            report.approved_by = request.user
            report.approved_at = timezone.now()
            report.status = 'approved'
            report.save()
            approved_count += 1
        self.message_user(request, f"Approved {approved_count} reports")
    approve_reports.short_description = "Approve selected reports"
    
    def archive_reports(self, request, queryset):
        """Archive selected reports"""
        updated = queryset.update(status='archived')
        self.message_user(request, f"Archived {updated} reports")
    archive_reports.short_description = "Archive selected reports"
    
    def regenerate_reports(self, request, queryset):
        """Regenerate selected reports"""
        from .services import AuditService
        regenerated_count = 0
        for report in queryset:
            try:
                report_data = AuditService._generate_report_data(report)
                report.report_data = report_data
                report.status = 'generated'
                report.save()
                regenerated_count += 1
            except Exception as e:
                self.message_user(request, f"Failed to regenerate report {report.id}: {str(e)}", level='ERROR')
        self.message_user(request, f"Regenerated {regenerated_count} reports")
    regenerate_reports.short_description = "Regenerate selected reports"

@admin.register(CustomPermission)
class PermissionAdmin(admin.ModelAdmin):
    """Admin for Permission model"""
    list_display = ('code', 'name', 'category', 'action', 'resource', 'is_system', 'is_dangerous')
    list_filter = ('category', 'action', 'is_system', 'is_dangerous', 'requires_verification')
    search_fields = ('code', 'name', 'description', 'resource')
    ordering = ('category', 'resource', 'action')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Permission Information', {
            'fields': ('code', 'name', 'description', 'category', 'action', 'resource')
        }),
        ('Permission Metadata', {
            'fields': ('is_system', 'is_dangerous', 'requires_verification')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_system', 'mark_as_dangerous', 'require_verification']
    
    def mark_as_system(self, request, queryset):
        """Mark selected permissions as system permissions"""
        updated = queryset.update(is_system=True)
        self.message_user(request, f"Marked {updated} permissions as system permissions")
    mark_as_system.short_description = "Mark as system permissions"
    
    def mark_as_dangerous(self, request, queryset):
        """Mark selected permissions as dangerous"""
        updated = queryset.update(is_dangerous=True)
        self.message_user(request, f"Marked {updated} permissions as dangerous")
    mark_as_dangerous.short_description = "Mark as dangerous permissions"
    
    def require_verification(self, request, queryset):
        """Mark selected permissions as requiring verification"""
        updated = queryset.update(requires_verification=True)
        self.message_user(request, f"Marked {updated} permissions as requiring verification")
    require_verification.short_description = "Require verification"

@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    """Admin for RolePermission model"""
    list_display = ('role', 'permission', 'is_active', 'assigned_by', 'assigned_date')
    list_filter = ('role', 'is_active', 'permission__category', 'assigned_date')
    search_fields = ('role', 'permission__code', 'permission__name', 'assigned_by__username')
    ordering = ('role', 'permission__category', 'permission__resource')
    readonly_fields = ('assigned_date',)
    
    fieldsets = (
        ('Role Permission Information', {
            'fields': ('role', 'permission', 'is_active')
        }),
        ('Assignment Details', {
            'fields': ('assigned_by', 'assigned_date', 'assigned_reason')
        }),
    )
    
    actions = ['activate_permissions', 'deactivate_permissions']
    
    def activate_permissions(self, request, queryset):
        """Activate selected role permissions"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f"Activated {updated} role permissions")
    activate_permissions.short_description = "Activate selected role permissions"
    
    def deactivate_permissions(self, request, queryset):
        """Deactivate selected role permissions"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f"Deactivated {updated} role permissions")
    deactivate_permissions.short_description = "Deactivate selected role permissions"

@admin.register(UserPermission)
class UserPermissionAdmin(admin.ModelAdmin):
    """Admin for UserPermission model"""
    list_display = ('user', 'permission', 'is_active', 'is_granted', 'expiry_date', 'assigned_by')
    list_filter = ('is_active', 'is_granted', 'permission__category', 'assigned_date', 'expiry_date')
    search_fields = ('user__username', 'user__email', 'permission__code', 'permission__name')
    ordering = ('user', 'permission__category', 'permission__resource')
    readonly_fields = ('assigned_date',)
    
    fieldsets = (
        ('User Permission Information', {
            'fields': ('user', 'permission', 'is_active', 'is_granted')
        }),
        ('Assignment Details', {
            'fields': ('assigned_by', 'assigned_date', 'assigned_reason', 'expiry_date')
        }),
    )
    
    actions = ['activate_permissions', 'deactivate_permissions', 'grant_permissions', 'deny_permissions']
    
    def activate_permissions(self, request, queryset):
        """Activate selected user permissions"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f"Activated {updated} user permissions")
    activate_permissions.short_description = "Activate selected user permissions"
    
    def deactivate_permissions(self, request, queryset):
        """Deactivate selected user permissions"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f"Deactivated {updated} user permissions")
    deactivate_permissions.short_description = "Deactivate selected user permissions"
    
    def grant_permissions(self, request, queryset):
        """Grant selected user permissions"""
        updated = queryset.update(is_granted=True)
        self.message_user(request, f"Granted {updated} user permissions")
    grant_permissions.short_description = "Grant selected user permissions"
    
    def deny_permissions(self, request, queryset):
        """Deny selected user permissions"""
        updated = queryset.update(is_granted=False)
        self.message_user(request, f"Denied {updated} user permissions")
    deny_permissions.short_description = "Deny selected user permissions"

@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    """Admin for UserRole model"""
    list_display = ('user', 'role', 'is_primary', 'is_active', 'is_verified', 'assigned_date')
    list_filter = ('role', 'is_primary', 'is_active', 'is_verified', 'assigned_date')
    search_fields = ('user__username', 'user__email', 'user__first_name', 'user__last_name')
    readonly_fields = ('assigned_date',)
    
    fieldsets = (
        ('Role Information', {
            'fields': ('user', 'role', 'is_primary', 'is_active')
        }),
        ('Assignment Details', {
            'fields': ('assigned_by', 'assigned_date', 'assigned_reason')
        }),
        ('Verification', {
            'fields': ('is_verified', 'verified_by', 'verified_date', 'verification_notes')
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Ensure only one primary role per user"""
        if obj.is_primary:
            # Set all other roles for this user as non-primary
            UserRole.objects.filter(user=obj.user, is_primary=True).exclude(id=obj.id).update(is_primary=False)
        super().save_model(request, obj, form, change)

class RoleVerificationDocumentInline(admin.TabularInline):
    """Inline admin for RoleVerificationDocument"""
    model = RoleVerificationDocument
    extra = 0
    readonly_fields = ('file_size', 'file_type', 'uploaded_at', 'verification_date')
    fields = ('document_type', 'document_name', 'document_file', 'is_verified', 'verification_notes')

@admin.register(RoleVerificationRequest)
class RoleVerificationRequestAdmin(admin.ModelAdmin):
    """Admin for RoleVerificationRequest model"""
    inlines = [RoleVerificationDocumentInline]
    list_display = ('user', 'requested_role', 'status', 'request_type', 'created_at', 'reviewed_by')
    list_filter = ('status', 'request_type', 'requested_role', 'created_at', 'review_date')
    search_fields = ('user__username', 'user__email', 'user__first_name', 'user__last_name', 'reason')
    readonly_fields = ('created_at', 'updated_at', 'review_date')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Request Information', {
            'fields': ('user', 'requested_role', 'request_type', 'status', 'reason', 'additional_info')
        }),
        ('Review Information', {
            'fields': ('reviewed_by', 'review_date', 'admin_notes', 'rejection_reason')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_requests', 'reject_requests']
    
    def approve_requests(self, request, queryset):
        """Approve selected verification requests"""
        from .services import RoleVerificationService
        
        approved_count = 0
        for verification_request in queryset.filter(status=RoleVerificationRequest.Status.PENDING):
            try:
                RoleVerificationService.approve_request(verification_request, request.user, "Approved via admin")
                approved_count += 1
            except Exception as e:
                self.message_user(request, f"Failed to approve request {verification_request.id}: {str(e)}", level='ERROR')
        
        self.message_user(request, f"Successfully approved {approved_count} verification requests")
    approve_requests.short_description = "Approve selected verification requests"
    
    def reject_requests(self, request, queryset):
        """Reject selected verification requests"""
        from .services import RoleVerificationService
        
        rejected_count = 0
        for verification_request in queryset.filter(status=RoleVerificationRequest.Status.PENDING):
            try:
                RoleVerificationService.reject_request(verification_request, request.user, "Rejected via admin")
                rejected_count += 1
            except Exception as e:
                self.message_user(request, f"Failed to reject request {verification_request.id}: {str(e)}", level='ERROR')
        
        self.message_user(request, f"Successfully rejected {rejected_count} verification requests")
    reject_requests.short_description = "Reject selected verification requests"
    
    def get_queryset(self, request):
        """Show pending requests first"""
        qs = super().get_queryset(request)
        return qs.extra(select={'status_order': "CASE WHEN status = 'pending' THEN 0 ELSE 1 END"}).order_by('status_order', '-created_at')

@admin.register(RoleVerificationDocument)
class RoleVerificationDocumentAdmin(admin.ModelAdmin):
    """Admin for RoleVerificationDocument model"""
    list_display = ('verification_request', 'document_type', 'document_name', 'is_verified', 'uploaded_at')
    list_filter = ('document_type', 'is_verified', 'uploaded_at', 'verification_date')
    search_fields = ('document_name', 'verification_request__user__username', 'verification_request__user__email')
    readonly_fields = ('file_size', 'file_type', 'uploaded_at', 'verification_date')
    ordering = ('-uploaded_at',)
    
    fieldsets = (
        ('Document Information', {
            'fields': ('verification_request', 'document_type', 'document_name', 'document_file')
        }),
        ('File Metadata', {
            'fields': ('file_size', 'file_type', 'uploaded_at'),
            'classes': ('collapse',)
        }),
        ('Verification', {
            'fields': ('is_verified', 'verified_by', 'verification_date', 'verification_notes')
        }),
    )

@admin.register(FaydaVerification)
class FaydaVerificationAdmin(admin.ModelAdmin):
    """Admin for FaydaVerification model"""
    list_display = ('user', 'fayda_id', 'verification_method', 'verification_status', 'created_at')
    list_filter = ('verification_method', 'verification_status', 'created_at')
    search_fields = ('user__username', 'fayda_id')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    """Admin for UserSession model"""
    list_display = ('user', 'session_id', 'login_method', 'ip_address', 'login_time', 'is_active')
    list_filter = ('login_method', 'is_active', 'login_time')
    search_fields = ('user__username', 'session_id', 'ip_address')
    readonly_fields = ('session_id', 'login_time')
    ordering = ('-login_time',)

# Register the custom User admin
admin.site.register(User, UserAdmin)
