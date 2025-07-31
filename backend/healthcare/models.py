from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid

User = get_user_model()

class Patient(models.Model):
    """Extended patient profile with health-specific information"""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_profile')
    
    # Demographics
    blood_type = models.CharField(max_length=5, choices=[
        ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-')
    ], blank=True)
    height = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)  # cm
    weight = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)  # kg
    
    # Medical info
    allergies = models.JSONField(default=list, blank=True)
    chronic_conditions = models.JSONField(default=list, blank=True)
    current_medications = models.JSONField(default=list, blank=True)
    
    # Emergency info
    emergency_contact_name = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=15, blank=True)
    emergency_contact_relationship = models.CharField(max_length=50, blank=True)
    
    # Consent and privacy
    data_sharing_consent = models.BooleanField(default=False)
    emergency_access_consent = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'patients'
        verbose_name = _('Patient')
        verbose_name_plural = _('Patients')
    
    def __str__(self):
        return f"Patient: {self.user.get_full_name()}"

class MedicalRecord(models.Model):
    """Electronic Health Record"""
    
    RECORD_TYPES = [
        ('consultation', 'Consultation'),
        ('test_result', 'Test Result'),
        ('prescription', 'Prescription'),
        ('vaccination', 'Vaccination'),
        ('surgery', 'Surgery'),
        ('imaging', 'Imaging'),
        ('lab_result', 'Laboratory Result'),
        ('emergency', 'Emergency Visit'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='medical_records')
    
    # Record details
    record_type = models.CharField(max_length=20, choices=RECORD_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    
    # Healthcare provider
    provider_name = models.CharField(max_length=100)
    provider_id = models.CharField(max_length=50, blank=True)
    facility_name = models.CharField(max_length=100)
    
    # Clinical data
    diagnosis = models.TextField(blank=True)
    symptoms = models.JSONField(default=list, blank=True)
    treatment = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    
    # Dates
    visit_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # File attachments
    attachments = models.JSONField(default=list, blank=True)  # Store file paths/URLs
    
    # Privacy and access
    is_emergency_accessible = models.BooleanField(default=False)
    requires_consent = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'medical_records'
        ordering = ['-visit_date', '-created_at']
    
    def __str__(self):
        return f"{self.record_type}: {self.title} - {self.patient}"

class HealthMetric(models.Model):
    """Patient health metrics tracking"""
    
    METRIC_TYPES = [
        ('blood_pressure', 'Blood Pressure'),
        ('heart_rate', 'Heart Rate'),
        ('blood_sugar', 'Blood Sugar'),
        ('weight', 'Weight'),
        ('temperature', 'Temperature'),
        ('oxygen_saturation', 'Oxygen Saturation'),
        ('respiratory_rate', 'Respiratory Rate'),
    ]
    
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='health_metrics')
    metric_type = models.CharField(max_length=20, choices=METRIC_TYPES)
    
    # Values
    systolic = models.IntegerField(null=True, blank=True)  # For blood pressure
    diastolic = models.IntegerField(null=True, blank=True)  # For blood pressure
    value = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    unit = models.CharField(max_length=20, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('normal', 'Normal'),
        ('elevated', 'Elevated'),
        ('high', 'High'),
        ('low', 'Low'),
        ('critical', 'Critical'),
    ], default='normal')
    
    # Metadata
    measured_at = models.DateTimeField()
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'health_metrics'
        ordering = ['-measured_at']
    
    def __str__(self):
        return f"{self.metric_type}: {self.value} {self.unit} - {self.patient}"

class Appointment(models.Model):
    """Appointment scheduling system"""
    
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_show', 'No Show'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    
    # Appointment details
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    appointment_type = models.CharField(max_length=50, choices=[
        ('consultation', 'Consultation'),
        ('follow_up', 'Follow-up'),
        ('emergency', 'Emergency'),
        ('routine_checkup', 'Routine Checkup'),
        ('specialist', 'Specialist Visit'),
    ])
    
    # Scheduling
    scheduled_date = models.DateField()
    scheduled_time = models.TimeField()
    duration = models.IntegerField(default=30)  # minutes
    
    # Healthcare provider
    doctor_name = models.CharField(max_length=100)
    doctor_id = models.CharField(max_length=50, blank=True)
    facility_name = models.CharField(max_length=100)
    
    # Status and tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    notes = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'appointments'
        ordering = ['scheduled_date', 'scheduled_time']
    
    def __str__(self):
        return f"{self.title} - {self.patient} on {self.scheduled_date}"

class Prescription(models.Model):
    """Prescription management"""
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('discontinued', 'Discontinued'),
        ('expired', 'Expired'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='prescriptions')
    medical_record = models.ForeignKey(MedicalRecord, on_delete=models.CASCADE, related_name='prescriptions', null=True, blank=True)
    
    # Medication details
    medication_name = models.CharField(max_length=200)
    generic_name = models.CharField(max_length=200, blank=True)
    dosage = models.CharField(max_length=100)
    frequency = models.CharField(max_length=100)
    duration = models.CharField(max_length=100, blank=True)
    quantity = models.CharField(max_length=100)
    
    # Prescription details
    prescribed_by = models.CharField(max_length=100)
    prescribed_date = models.DateField()
    expiry_date = models.DateField(null=True, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    refills_remaining = models.IntegerField(default=0)
    
    # Instructions
    instructions = models.TextField(blank=True)
    side_effects = models.TextField(blank=True)
    contraindications = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'prescriptions'
        ordering = ['-prescribed_date']
    
    def __str__(self):
        return f"{self.medication_name} - {self.patient}"

class EmergencyContact(models.Model):
    """Emergency contact information"""
    
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='emergency_contacts')
    
    # Contact details
    name = models.CharField(max_length=100)
    relationship = models.CharField(max_length=50)
    phone_number = models.CharField(max_length=15)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    
    # Priority and access
    is_primary = models.BooleanField(default=False)
    can_access_medical_info = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'emergency_contacts'
        ordering = ['-is_primary', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.relationship}) - {self.patient}"

class EmergencyPlan(models.Model):
    """Emergency response plan for patients"""
    
    patient = models.OneToOneField(Patient, on_delete=models.CASCADE, related_name='emergency_plan')
    
    # Emergency info
    blood_type = models.CharField(max_length=5, choices=[
        ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-')
    ], blank=True)
    allergies = models.JSONField(default=list, blank=True)
    chronic_conditions = models.JSONField(default=list, blank=True)
    
    # Emergency instructions
    emergency_instructions = models.TextField(blank=True)
    do_not_resuscitate = models.BooleanField(default=False)
    organ_donor = models.BooleanField(default=False)
    
    # Quick access info
    current_medications = models.JSONField(default=list, blank=True)
    recent_surgeries = models.JSONField(default=list, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'emergency_plans'
    
    def __str__(self):
        return f"Emergency Plan - {self.patient}"

class SymptomLog(models.Model):
    """Patient symptom tracking for AI health analysis"""
    
    SEVERITY_CHOICES = [
        (1, 'Mild'),
        (2, 'Moderate'),
        (3, 'Severe'),
        (4, 'Very Severe'),
        (5, 'Critical'),
    ]
    
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='symptom_logs')
    
    # Symptom details
    symptoms = models.JSONField()  # List of symptoms
    severity = models.IntegerField(choices=SEVERITY_CHOICES)
    duration = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    
    # Context
    triggers = models.JSONField(default=list, blank=True)
    medications_taken = models.JSONField(default=list, blank=True)
    
    # AI analysis
    ai_analysis = models.JSONField(default=dict, blank=True)
    recommendations = models.JSONField(default=list, blank=True)
    
    # Timestamps
    logged_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'symptom_logs'
        ordering = ['-logged_at']
    
    def __str__(self):
        return f"Symptoms: {', '.join(self.symptoms)} - {self.patient}"

class AuditLog(models.Model):
    """Audit trail for all healthcare data access and changes"""
    
    ACTION_TYPES = [
        ('view', 'View'),
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('access', 'Access'),
        ('consent_granted', 'Consent Granted'),
        ('consent_revoked', 'Consent Revoked'),
    ]
    
    # User and session info
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='audit_logs')
    session_id = models.CharField(max_length=100, blank=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    
    # Action details
    action = models.CharField(max_length=20, choices=ACTION_TYPES)
    resource_type = models.CharField(max_length=50)  # 'patient', 'medical_record', etc.
    resource_id = models.CharField(max_length=50, blank=True)
    
    # Details
    description = models.TextField()
    details = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'audit_logs'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.action} {self.resource_type} by {self.user} at {self.timestamp}"
