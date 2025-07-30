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
    
    # Basic fields
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.PATIENT)
    phone_number = models.CharField(max_length=15, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    
    # Fayda integration
    fayda_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    fayda_verified = models.BooleanField(default=False)
    fayda_verification_date = models.DateTimeField(null=True, blank=True)
    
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
