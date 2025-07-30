from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, FaydaVerification, UserSession

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'fayda_id', 'fayda_verified', 'is_active']
    list_filter = ['role', 'fayda_verified', 'is_active', 'is_staff', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'fayda_id']
    ordering = ['-date_joined']
    
    fieldsets = UserAdmin.fieldsets + (
        ('Fayda Integration', {
            'fields': ('fayda_id', 'fayda_verified', 'fayda_verification_date', 'biometric_hash')
        }),
        ('Profile Information', {
            'fields': ('role', 'phone_number', 'date_of_birth', 'profile_picture', 'address', 'emergency_contact')
        }),
        ('Consent & Privacy', {
            'fields': ('data_consent', 'consent_date')
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Fayda Integration', {
            'fields': ('fayda_id', 'role')
        }),
    )

@admin.register(FaydaVerification)
class FaydaVerificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'fayda_id', 'verification_method', 'verification_status', 'created_at']
    list_filter = ['verification_method', 'verification_status', 'created_at']
    search_fields = ['user__username', 'user__email', 'fayda_id']
    readonly_fields = ['created_at']
    ordering = ['-created_at']

@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'session_id', 'login_method', 'ip_address', 'login_time', 'is_active']
    list_filter = ['login_method', 'is_active', 'login_time']
    search_fields = ['user__username', 'user__email', 'session_id', 'ip_address']
    readonly_fields = ['login_time']
    ordering = ['-login_time']
