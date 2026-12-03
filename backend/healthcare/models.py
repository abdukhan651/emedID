from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid

User = get_user_model()

class HealthcareFacility(models.Model):
    """Registered healthcare institutions for the national eMedID ecosystem"""
    
    class FacilityType(models.TextChoices):
        HOSPITAL = 'hospital', _('Hospital')
        CLINIC = 'clinic', _('Clinic')
        LABORATORY = 'laboratory', _('Laboratory')
        PHARMACY = 'pharmacy', _('Pharmacy')
        HEALTH_BUREAU = 'health_bureau', _('Health Bureau')
        EMERGENCY_UNIT = 'emergency_unit', _('Emergency Unit')
        SPECIALIZED_CENTER = 'specialized_center', _('Specialized Center')
    
    class RegistrationStatus(models.TextChoices):
        PENDING = 'pending', _('Pending Review')
        ACTIVE = 'active', _('Active')
        SUSPENDED = 'suspended', _('Suspended')
        REVOKED = 'revoked', _('Revoked')
        INACTIVE = 'inactive', _('Inactive')
    
    # Facility identification
    facility_id = models.CharField(max_length=50, unique=True, help_text="Unique facility identifier in national system")
    name = models.CharField(max_length=200)
    facility_type = models.CharField(max_length=30, choices=FacilityType.choices)
    registration_status = models.CharField(max_length=20, choices=RegistrationStatus.choices, default=RegistrationStatus.PENDING)
    
    # Contact and location information
    address = models.TextField()
    city = models.CharField(max_length=100)
    region = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20, blank=True)
    phone_number = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    
    # Facility details
    license_number = models.CharField(max_length=100, blank=True)
    registration_date = models.DateField(null=True, blank=True)
    capacity = models.IntegerField(null=True, blank=True, help_text="Number of patients facility can serve")
    
    # Administrative information
    administrator_name = models.CharField(max_length=100)
    administrator_contact = models.CharField(max_length=20)
    administrator_email = models.EmailField()
    
    # Technical capabilities
    has_electronic_records = models.BooleanField(default=True)
    has_laboratory_services = models.BooleanField(default=False)
    has_pharmacy_services = models.BooleanField(default=False)
    has_emergency_services = models.BooleanField(default=False)
    has_imaging_services = models.BooleanField(default=False)
    
    # Network integration
    is_connected_to_national_network = models.BooleanField(default=False)
    can_share_records = models.BooleanField(default=True)
    can_access_shared_records = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_audit_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'healthcare_facilities'
        ordering = ['name']
        verbose_name = _('Healthcare Facility')
        verbose_name_plural = _('Healthcare Facilities')
        indexes = [
            models.Index(fields=['facility_type', 'registration_status']),
            models.Index(fields=['region', 'city']),
            models.Index(fields=['facility_id']),
        ]
    
    def __str__(self):
        return f"{self.name} ({str(self.get_facility_type_display())}) - {self.facility_id}"
    
    def is_active(self):
        """Check if facility is active and can participate in record sharing"""
        return self.registration_status == self.RegistrationStatus.ACTIVE
    
    def can_share_records_enabled(self):
        """Check if facility can share patient records"""
        return self.is_active() and self.can_share_records
    
    def can_access_shared_records_enabled(self):
        """Check if facility can access shared patient records"""
        return self.is_active() and self.can_access_shared_records
    
    def get_staff_count(self):
        """Get number of verified staff members"""
        return self.facility_staff.filter(verification_status=FacilityStaff.VerificationStatus.VERIFIED).count()
    
    def get_patient_count(self):
        """Get number of patients registered at this facility"""
        # Count patients who have this facility as primary or registered
        primary_count = self.primary_patients.count()
        registered_count = self.registered_patients.count()
        return primary_count + registered_count

class FacilityStaff(models.Model):
    """Staff members linked to healthcare facilities"""
    
    class StaffRole(models.TextChoices):
        DOCTOR = 'doctor', _('Doctor')
        NURSE = 'nurse', _('Nurse')
        PHARMACIST = 'pharmacist', _('Pharmacist')
        LAB_TECHNICIAN = 'lab_technician', _('Laboratory Technician')
        ADMINISTRATOR = 'administrator', _('Administrator')
        RECEPTIONIST = 'receptionist', _('Receptionist')
        SPECIALIST = 'specialist', _('Specialist')
        INTERN = 'intern', _('Intern')
        RESIDENT = 'resident', _('Resident')
    
    class VerificationStatus(models.TextChoices):
        PENDING = 'pending', _('Pending Verification')
        VERIFIED = 'verified', _('Verified')
        REJECTED = 'rejected', _('Rejected')
        EXPIRED = 'expired', _('Expired')
    
    # Staff identification
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='facility_affiliations')
    facility = models.ForeignKey(HealthcareFacility, on_delete=models.CASCADE, related_name='facility_staff')
    staff_id = models.CharField(max_length=50, unique=True, help_text="Unique staff identifier within facility")
    
    # Role and status
    role = models.CharField(max_length=30, choices=StaffRole.choices)
    is_primary_facility = models.BooleanField(default=True, help_text="Primary facility for this staff member")
    is_active = models.BooleanField(default=True)
    verification_status = models.CharField(max_length=20, choices=VerificationStatus.choices, default=VerificationStatus.PENDING)
    
    # Professional credentials
    license_number = models.CharField(max_length=100, blank=True)
    specialization = models.CharField(max_length=100, blank=True)
    qualifications = models.JSONField(default=list, blank=True, help_text="List of professional qualifications")
    
    # Assignment details
    assigned_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='staff_assignments_given'
    )
    assigned_date = models.DateTimeField(auto_now_add=True)
    assignment_reason = models.TextField(blank=True)
    
    # Verification details
    verified_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='staff_verifications_given'
    )
    verification_date = models.DateTimeField(null=True, blank=True)
    verification_notes = models.TextField(blank=True)
    verification_documents = models.JSONField(default=list, blank=True, help_text="List of verification document IDs")
    
    # Access permissions
    can_create_records = models.BooleanField(default=True)
    can_access_shared_records = models.BooleanField(default=True)
    can_verify_other_staff = models.BooleanField(default=False)
    can_manage_facility = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_activity = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'facility_staff'
        unique_together = ['user', 'facility', 'role']
        ordering = ['facility', 'role', 'user__first_name']
        verbose_name = _('Facility Staff')
        verbose_name_plural = _('Facility Staff')
        indexes = [
            models.Index(fields=['facility', 'verification_status']),
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['role', 'verification_status']),
        ]
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {str(self.get_role_display())} at {self.facility.name}"
    
    def is_verified(self):
        """Check if staff member is verified"""
        return self.verification_status == self.VerificationStatus.VERIFIED
    
    def can_perform_action(self, action):
        """Check if staff member can perform specific actions"""
        if not self.is_active or not self.is_verified():
            return False
        
        # Define role-based permissions
        role_permissions = {
            self.StaffRole.DOCTOR: ['create_records', 'access_shared_records', 'prescribe_medications'],
            self.StaffRole.NURSE: ['create_records', 'access_shared_records', 'administer_medications'],
            self.StaffRole.PHARMACIST: ['access_shared_records', 'dispense_medications', 'verify_prescriptions'],
            self.StaffRole.ADMINISTRATOR: ['manage_facility', 'verify_staff', 'access_audit_logs'],
            self.StaffRole.LAB_TECHNICIAN: ['create_lab_records', 'access_shared_records'],
        }
        
        return action in role_permissions.get(self.role, [])
    
    def get_facility_permissions(self):
        """Get list of permissions for this staff member at this facility"""
        permissions = []
        
        if self.can_create_records:
            permissions.append('create_records')
        if self.can_access_shared_records:
            permissions.append('access_shared_records')
        if self.can_verify_other_staff:
            permissions.append('verify_staff')
        if self.can_manage_facility:
            permissions.append('manage_facility')
        
        # Add role-specific permissions
        role_permissions = self.can_perform_action.__defaults__[0]
        permissions.extend(role_permissions)
        
        return list(set(permissions))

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
    
    # Cross-facility access
    primary_facility = models.ForeignKey(
        HealthcareFacility, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='primary_patients',
        help_text="Primary healthcare facility for this patient"
    )
    registered_facilities = models.ManyToManyField(
        HealthcareFacility, 
        blank=True, 
        related_name='registered_patients',
        help_text="All facilities where patient has received care"
    )
    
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
    """Electronic Health Record with cross-facility sharing capabilities"""
    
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
    
    # Healthcare provider and facility
    provider_name = models.CharField(max_length=100)
    provider_id = models.CharField(max_length=50, blank=True)
    originating_facility = models.ForeignKey(
        HealthcareFacility, 
        on_delete=models.CASCADE, 
        related_name='originated_records',
        help_text="Facility where this record was created"
    )
    created_by_staff = models.ForeignKey(
        FacilityStaff, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='created_records',
        help_text="Staff member who created this record"
    )
    
    # Clinical data
    diagnosis = models.TextField(blank=True)
    symptoms = models.JSONField(default=list, blank=True)
    treatment = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    
    # Cross-facility sharing
    shared_with_facilities = models.ManyToManyField(
        HealthcareFacility, 
        blank=True, 
        related_name='shared_records',
        help_text="Facilities that have access to this record"
    )
    consent_for_sharing = models.BooleanField(default=False, help_text="Patient consent for cross-facility sharing")
    sharing_level = models.CharField(
        max_length=20, 
        choices=[
            ('private', 'Private - Only originating facility'),
            ('consent_required', 'Consent Required - Patient approval needed'),
            ('emergency_only', 'Emergency Only - Available in emergencies'),
            ('full_share', 'Full Share - Available to all authorized facilities'),
        ],
        default='consent_required'
    )
    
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
    
    def is_expired(self):
        """Return True when the prescription is past its expiry date."""
        if not self.expiry_date:
            return False
        from django.utils import timezone
        return self.expiry_date < timezone.now().date()

    def has_refills_remaining(self):
        """Return True when at least one refill can still be consumed."""
        return self.refills_remaining > 0

    def is_dispense_eligible(self):
        """Return True when the prescription may be dispensed by a pharmacy."""
        return self.status == 'active' and not self.is_expired() and self.has_refills_remaining()

    def get_dispense_count(self):
        """Return the number of durable dispense events for this prescription."""
        return self.dispenses.count()

    def get_last_dispense(self):
        """Return the newest dispense event or None when it has never been dispensed."""
        return self.dispenses.order_by('-dispensed_at', '-id').first()

    def get_last_dispensed_at(self):
        """Return the timestamp for the newest dispense event, if present."""
        last_dispense = self.get_last_dispense()
        return last_dispense.dispensed_at if last_dispense else None

    def get_low_refill_payload(self):
        """Return the public low-refill summary shape for pharmacy dashboards."""
        return {
            'id': str(self.id),
            'patient': self.patient_id,
            'patient_name': self.patient.user.get_full_name(),
            'medication_name': self.medication_name,
            'refills_remaining': self.refills_remaining,
            'status': self.status,
        }
    def __str__(self):
        return f"{self.medication_name} - {self.patient}"

class PrescriptionDispense(models.Model):
    """Durable pharmacy handoff event for a prescription refill."""

    prescription = models.ForeignKey(Prescription, on_delete=models.CASCADE, related_name='dispenses')
    facility = models.ForeignKey(HealthcareFacility, on_delete=models.CASCADE, related_name='prescription_dispenses')
    quantity_dispensed = models.PositiveIntegerField()
    dispensed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='prescription_dispenses')
    dispensed_by_name = models.CharField(max_length=100)
    batch_number = models.CharField(max_length=100)
    notes = models.TextField(blank=True)
    dispensed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'prescription_dispenses'
        ordering = ['-dispensed_at', '-id']
        constraints = [
            models.UniqueConstraint(
                fields=['prescription', 'facility', 'batch_number'],
                name='unique_prescription_facility_batch_dispense',
            )
        ]
        indexes = [
            models.Index(fields=['prescription', 'dispensed_at']),
            models.Index(fields=['facility', 'dispensed_at']),
            models.Index(fields=['batch_number']),
        ]

    def get_actor_display_name(self):
        """Return the best available public display name for the dispensing actor."""
        if self.dispensed_by:
            return self.dispensed_by.get_full_name() or self.dispensed_by.username
        return self.dispensed_by_name
    def get_public_batch_summary(self):
        """Return the compact public shape used by dispense summary responses."""
        return {
            'batch_number': self.batch_number,
            'facility': self.facility_id,
            'facility_name': self.facility.name,
            'dispensed_at': self.dispensed_at.isoformat(),
        }
    def __str__(self):
        return f"{self.prescription.medication_name} dispensed at {self.facility.name}"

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
    
    # Emergency access consent
    allow_emergency_access = models.BooleanField(default=False, help_text="Patient consent for emergency personnel to access medical information via QR code")
    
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

# Note: AuditLog model moved to users app to avoid conflicts
# Use users.AuditLog for all audit logging needs
