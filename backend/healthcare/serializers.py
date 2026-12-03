from rest_framework import serializers
from django.contrib.auth import get_user_model
import uuid
from .models import (
    HealthcareFacility, FacilityStaff, Patient, MedicalRecord, HealthMetric, 
    Appointment, Prescription, PrescriptionDispense, EmergencyContact, EmergencyPlan, SymptomLog
)

User = get_user_model()

class UUIDModelSerializer(serializers.ModelSerializer):
    """Base serializer that automatically converts UUID fields to strings"""
    
    def to_representation(self, instance):
        """Convert UUID fields to strings for JSON serialization"""
        data = super().to_representation(instance)
        # Convert any UUID fields to strings
        for field_name, value in data.items():
            if isinstance(value, uuid.UUID):
                data[field_name] = str(value)
        return data

# Healthcare Facility Serializers
class HealthcareFacilitySerializer(serializers.ModelSerializer):
    """Serializer for healthcare facilities"""
    facility_type_display = serializers.CharField(source='get_facility_type_display', read_only=True)
    registration_status_display = serializers.CharField(source='get_registration_status_display', read_only=True)
    staff_count = serializers.SerializerMethodField()
    patient_count = serializers.SerializerMethodField()
    
    class Meta:
        model = HealthcareFacility
        fields = [
            'id', 'facility_id', 'name', 'facility_type', 'facility_type_display',
            'registration_status', 'registration_status_display', 'address', 'city', 'region',
            'postal_code', 'phone_number', 'email', 'website', 'license_number',
            'registration_date', 'capacity', 'administrator_name', 'administrator_contact',
            'administrator_email', 'has_electronic_records', 'has_laboratory_services',
            'has_pharmacy_services', 'has_emergency_services', 'has_imaging_services',
            'is_connected_to_national_network', 'can_share_records', 'can_access_shared_records',
            'created_at', 'updated_at', 'last_audit_date', 'staff_count', 'patient_count'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_audit_date']
    
    def get_staff_count(self, obj):
        return obj.get_staff_count()
    
    def get_patient_count(self, obj):
        return obj.get_patient_count()

class HealthcareFacilityCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating healthcare facilities"""
    
    class Meta:
        model = HealthcareFacility
        fields = [
            'facility_id', 'name', 'facility_type', 'address', 'city', 'region',
            'postal_code', 'phone_number', 'email', 'website', 'license_number',
            'registration_date', 'capacity', 'administrator_name', 'administrator_contact',
            'administrator_email', 'has_electronic_records', 'has_laboratory_services',
            'has_pharmacy_services', 'has_emergency_services', 'has_imaging_services',
            'is_connected_to_national_network', 'can_share_records', 'can_access_shared_records'
        ]
    
    def validate_facility_id(self, value):
        """Ensure facility_id is unique"""
        if HealthcareFacility.objects.filter(facility_id=value).exists():
            raise serializers.ValidationError("A facility with this ID already exists.")
        return value

class HealthcareFacilityUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating healthcare facilities"""
    
    class Meta:
        model = HealthcareFacility
        fields = [
            'name', 'facility_type', 'registration_status', 'address', 'city', 'region',
            'postal_code', 'phone_number', 'email', 'website', 'license_number',
            'registration_date', 'capacity', 'administrator_name', 'administrator_contact',
            'administrator_email', 'has_electronic_records', 'has_laboratory_services',
            'has_pharmacy_services', 'has_emergency_services', 'has_imaging_services',
            'is_connected_to_national_network', 'can_share_records', 'can_access_shared_records'
        ]

# Facility Staff Serializers
class FacilityStaffSerializer(serializers.ModelSerializer):
    """Serializer for facility staff"""
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    facility_name = serializers.CharField(source='facility.name', read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    verification_status_display = serializers.CharField(source='get_verification_status_display', read_only=True)
    facility_permissions = serializers.SerializerMethodField()
    
    class Meta:
        model = FacilityStaff
        fields = [
            'id', 'user', 'user_name', 'user_email', 'facility', 'facility_name',
            'staff_id', 'role', 'role_display', 'is_primary_facility', 'is_active',
            'verification_status', 'verification_status_display', 'license_number',
            'specialization', 'qualifications', 'assigned_by', 'assigned_date',
            'assignment_reason', 'verified_by', 'verification_date', 'verification_notes',
            'verification_documents', 'can_create_records', 'can_access_shared_records',
            'can_verify_other_staff', 'can_manage_facility', 'created_at', 'updated_at',
            'last_activity', 'facility_permissions'
        ]
        read_only_fields = ['id', 'assigned_date', 'created_at', 'updated_at']
    
    def get_facility_permissions(self, obj):
        return obj.get_facility_permissions()

class FacilityStaffCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating facility staff"""
    
    class Meta:
        model = FacilityStaff
        fields = [
            'user', 'facility', 'staff_id', 'role', 'is_primary_facility',
            'license_number', 'specialization', 'qualifications', 'assignment_reason',
            'can_create_records', 'can_access_shared_records', 'can_verify_other_staff',
            'can_manage_facility'
        ]
    
    def validate_staff_id(self, value):
        """Ensure staff_id is unique"""
        if FacilityStaff.objects.filter(staff_id=value).exists():
            raise serializers.ValidationError("A staff member with this ID already exists.")
        return value
    
    def validate(self, data):
        """Validate staff assignment"""
        user = data.get('user')
        facility = data.get('facility')
        role = data.get('role')
        
        # Check if user is already assigned to this facility with this role
        if FacilityStaff.objects.filter(user=user, facility=facility, role=role).exists():
            raise serializers.ValidationError("This user is already assigned to this facility with this role.")
        
        return data

class FacilityStaffUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating facility staff"""
    
    class Meta:
        model = FacilityStaff
        fields = [
            'role', 'is_primary_facility', 'is_active', 'verification_status',
            'license_number', 'specialization', 'qualifications', 'verification_notes',
            'verification_documents', 'can_create_records', 'can_access_shared_records',
            'can_verify_other_staff', 'can_manage_facility'
        ]

class StaffVerificationSerializer(serializers.ModelSerializer):
    """Serializer for staff verification"""
    
    class Meta:
        model = FacilityStaff
        fields = ['verification_status', 'verification_notes']
    
    def validate_verification_status(self, value):
        """Validate verification status change"""
        if value not in ['verified', 'rejected', 'expired']:
            raise serializers.ValidationError("Invalid verification status.")
        return value

# Enhanced Patient Serializer with Facility Support
class PatientSerializer(serializers.ModelSerializer):
    """Enhanced patient serializer with facility support"""
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    primary_facility_name = serializers.CharField(source='primary_facility.name', read_only=True)
    registered_facilities_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Patient
        fields = [
            'id', 'user', 'user_name', 'user_email', 'blood_type', 'height', 'weight',
            'allergies', 'chronic_conditions', 'current_medications',
            'emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relationship',
            'data_sharing_consent', 'emergency_access_consent', 'primary_facility',
            'primary_facility_name', 'registered_facilities', 'registered_facilities_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_registered_facilities_count(self, obj):
        return obj.registered_facilities.count()

# Enhanced Medical Record Serializer with Cross-Facility Support
class MedicalRecordSerializer(UUIDModelSerializer):
    """Enhanced medical record serializer with cross-facility sharing"""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    originating_facility_name = serializers.CharField(source='originating_facility.name', read_only=True)
    created_by_staff_name = serializers.CharField(source='created_by_staff.user.get_full_name', read_only=True)
    shared_facilities_count = serializers.SerializerMethodField()
    sharing_level_display = serializers.CharField(source='get_sharing_level_display', read_only=True)
    
    class Meta:
        model = MedicalRecord
        fields = [
            'id', 'patient', 'patient_name', 'record_type', 'title', 'description',
            'provider_name', 'provider_id', 'originating_facility', 'originating_facility_name',
            'created_by_staff', 'created_by_staff_name', 'diagnosis', 'symptoms', 'treatment',
            'notes', 'shared_with_facilities', 'shared_facilities_count', 'consent_for_sharing',
            'sharing_level', 'sharing_level_display', 'visit_date', 'attachments',
            'is_emergency_accessible', 'requires_consent', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_shared_facilities_count(self, obj):
        return obj.shared_with_facilities.count()
    
class MedicalRecordCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating medical records with facility context"""
    
    class Meta:
        model = MedicalRecord
        fields = [
            'patient', 'record_type', 'title', 'description', 'provider_name', 'provider_id',
            'originating_facility', 'created_by_staff', 'diagnosis', 'symptoms', 'treatment',
            'notes', 'shared_with_facilities', 'consent_for_sharing', 'sharing_level',
            'visit_date', 'attachments', 'is_emergency_accessible', 'requires_consent'
        ]
    
    def validate(self, data):
        """Validate medical record creation"""
        # Ensure originating facility is provided
        if not data.get('originating_facility'):
            raise serializers.ValidationError("Originating facility is required.")
        
        # Validate sharing level based on consent
        sharing_level = data.get('sharing_level', 'consent_required')
        consent_for_sharing = data.get('consent_for_sharing', False)
        
        if sharing_level in ['full_share', 'emergency_only'] and not consent_for_sharing:
            raise serializers.ValidationError("Patient consent is required for this sharing level.")
        
        return data

# Cross-Facility Access Serializers
class CrossFacilityAccessRequestSerializer(serializers.Serializer):
    """Serializer for requesting cross-facility access to records"""
    requesting_facility = serializers.PrimaryKeyRelatedField(queryset=HealthcareFacility.objects.filter(registration_status='active'))
    patient_id = serializers.CharField()
    record_ids = serializers.ListField(child=serializers.UUIDField(), required=False)
    access_purpose = serializers.CharField(max_length=200)
    clinical_justification = serializers.CharField(required=False)
    emergency_access = serializers.BooleanField(default=False)
    
    def validate(self, data):
        """Validate access request"""
        requesting_facility = data.get('requesting_facility')
        emergency_access = data.get('emergency_access', False)
        
        # Check if requesting facility can access shared records
        if not requesting_facility.can_access_shared_records and not emergency_access:
            raise serializers.ValidationError("This facility is not authorized to access shared records.")
        
        return data

class CrossFacilityAccessResponseSerializer(serializers.Serializer):
    """Serializer for cross-facility access response"""
    access_granted = serializers.BooleanField()
    records_available = serializers.ListField(child=MedicalRecordSerializer(), required=False)
    access_reason = serializers.CharField(required=False)
    consent_required = serializers.BooleanField(default=False)
    emergency_override = serializers.BooleanField(default=False)

# Facility Statistics Serializers
class FacilityStatisticsSerializer(serializers.Serializer):
    """Serializer for facility statistics"""
    facility_id = serializers.CharField()
    facility_name = serializers.CharField()
    total_staff = serializers.IntegerField()
    verified_staff = serializers.IntegerField()
    total_patients = serializers.IntegerField()
    total_records = serializers.IntegerField()
    shared_records_count = serializers.IntegerField()
    access_requests_count = serializers.IntegerField()
    last_activity = serializers.DateTimeField()

# Existing serializers (keep them as they are)
class HealthMetricSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    recorded_by_name = serializers.CharField(source='recorded_by.get_full_name', read_only=True)
    
    class Meta:
        model = HealthMetric
        fields = '__all__'
    
class AppointmentSerializer(UUIDModelSerializer):
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    
    class Meta:
        model = Appointment
        fields = '__all__'
    
    def to_representation(self, instance):
        """Convert UUID fields to strings for JSON serialization"""
        data = super().to_representation(instance)
        # Convert any UUID fields to strings
        for field_name, value in data.items():
            if hasattr(value, 'hex'):  # Check if it's a UUID
                data[field_name] = str(value)
        return data

class PrescriptionDispenseSerializer(UUIDModelSerializer):
    facility_name = serializers.CharField(source='facility.name', read_only=True)

    class Meta:
        model = PrescriptionDispense
        fields = [
            'id', 'prescription', 'facility', 'facility_name', 'quantity_dispensed',
            'dispensed_by', 'dispensed_by_name', 'batch_number', 'notes', 'dispensed_at'
        ]
        read_only_fields = ['id', 'dispensed_at']


class PrescriptionDispenseHistorySerializer(PrescriptionDispenseSerializer):
    medication_name = serializers.CharField(source='prescription.medication_name', read_only=True)

    class Meta(PrescriptionDispenseSerializer.Meta):
        fields = [
            'id', 'prescription', 'medication_name', 'facility', 'facility_name',
            'quantity_dispensed', 'dispensed_by', 'dispensed_by_name', 'batch_number',
            'notes', 'dispensed_at'
        ]


class PrescriptionDispenseRequestSerializer(serializers.Serializer):
    facility = serializers.PrimaryKeyRelatedField(queryset=HealthcareFacility.objects.all())
    quantity_dispensed = serializers.IntegerField(min_value=1)
    dispensed_by_name = serializers.CharField(max_length=100, allow_blank=False, trim_whitespace=True)
    batch_number = serializers.CharField(max_length=100, allow_blank=False, trim_whitespace=True)
    notes = serializers.CharField(required=False, allow_blank=True, default='')


class PrescriptionSerializer(UUIDModelSerializer):
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    dispense_count = serializers.SerializerMethodField()
    last_dispensed_at = serializers.SerializerMethodField()
    dispense_history = serializers.SerializerMethodField()

    class Meta:
        model = Prescription
        fields = '__all__'

    def get_dispense_count(self, obj):
        return obj.dispenses.count()

    def get_last_dispensed_at(self, obj):
        latest = obj.dispenses.order_by('-dispensed_at', '-id').first()
        return latest.dispensed_at.isoformat() if latest else None

    def get_dispense_history(self, obj):
        dispenses = obj.dispenses.order_by('-dispensed_at', '-id')
        return PrescriptionDispenseSerializer(dispenses, many=True).data
    
class EmergencyContactSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    
    class Meta:
        model = EmergencyContact
        fields = '__all__'
        read_only_fields = ['patient']  # Patient will be set automatically

class EmergencyPlanSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    
    class Meta:
        model = EmergencyPlan
        fields = '__all__'
        read_only_fields = ['patient']  # Patient will be set automatically

class SymptomLogSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    
    class Meta:
        model = SymptomLog
        fields = '__all__'

class SymptomAnalysisRequestSerializer(serializers.Serializer):
    """Serializer for AI symptom analysis requests"""
    symptoms = serializers.ListField(child=serializers.CharField())
    severity = serializers.IntegerField(min_value=1, max_value=5)
    duration = serializers.CharField(required=False, allow_blank=True)
    description = serializers.CharField(required=False, allow_blank=True)
    age = serializers.IntegerField(required=False)
    gender = serializers.CharField(required=False)
    existing_conditions = serializers.ListField(child=serializers.CharField(), required=False)
    current_medications = serializers.ListField(child=serializers.CharField(), required=False)

class SymptomAnalysisResponseSerializer(serializers.Serializer):
    """Serializer for AI symptom analysis responses"""
    possible_conditions = serializers.ListField()
    severity_assessment = serializers.CharField()
    recommendations = serializers.ListField()
    urgent_care_needed = serializers.BooleanField()
    follow_up_required = serializers.BooleanField()
    confidence_score = serializers.FloatField()

class HealthRecommendationSerializer(serializers.Serializer):
    """Serializer for health recommendations"""
    category = serializers.CharField()
    title = serializers.CharField()
    description = serializers.CharField()
    priority = serializers.CharField()
    impact = serializers.CharField()
    actionable_steps = serializers.ListField(required=False)

class MedicationInteractionSerializer(serializers.Serializer):
    """Serializer for medication interaction checks"""
    medication = serializers.CharField()
    interaction = serializers.CharField()
    severity = serializers.CharField()
    recommendation = serializers.CharField()
    contraindicated = serializers.BooleanField()

# AuditLogSerializer moved to users app to avoid conflicts

class PatientDashboardSerializer(serializers.Serializer):
    """Serializer for patient dashboard data"""
    patient = serializers.DictField()
    recent_appointments = serializers.ListField()
    active_prescriptions = serializers.ListField()
    recent_health_metrics = serializers.ListField()
    emergency_plan = serializers.DictField(allow_null=True)
    upcoming_appointments_count = serializers.IntegerField()
    overdue_medications_count = serializers.IntegerField()
    health_alerts = serializers.ListField()

class EmergencyAccessSerializer(serializers.Serializer):
    """Serializer for emergency access data"""
    patient_name = serializers.CharField()
    blood_type = serializers.CharField()
    allergies = serializers.ListField()
    chronic_conditions = serializers.ListField()
    current_medications = serializers.ListField()
    emergency_contacts = EmergencyContactSerializer(many=True)
    emergency_instructions = serializers.CharField()
    do_not_resuscitate = serializers.BooleanField()
    organ_donor = serializers.BooleanField()

# Facility Administration Serializers
class CreateStaffMemberSerializer(serializers.Serializer):
    """Serializer for creating a complete staff member (User + UserRole + FacilityStaff)"""
    # User fields
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    first_name = serializers.CharField(max_length=30)
    last_name = serializers.CharField(max_length=30)
    phone_number = serializers.CharField(max_length=15, required=False, allow_blank=True)
    date_of_birth = serializers.DateField(required=False, allow_null=True)
    address = serializers.CharField(required=False, allow_blank=True)
    
    # Facility staff fields
    facility = serializers.PrimaryKeyRelatedField(queryset=HealthcareFacility.objects.filter(registration_status='active'))
    staff_id = serializers.CharField(max_length=50)
    role = serializers.ChoiceField(choices=FacilityStaff.StaffRole.choices)
    is_primary_facility = serializers.BooleanField(default=True)
    
    # Professional credentials
    license_number = serializers.CharField(max_length=100, required=False, allow_blank=True)
    specialization = serializers.CharField(max_length=100, required=False, allow_blank=True)
    qualifications = serializers.ListField(child=serializers.CharField(), required=False)
    
    # Access permissions
    can_create_records = serializers.BooleanField(default=True)
    can_access_shared_records = serializers.BooleanField(default=True)
    can_verify_other_staff = serializers.BooleanField(default=False)
    can_manage_facility = serializers.BooleanField(default=False)
    
    # Assignment details
    assignment_reason = serializers.CharField(required=False, allow_blank=True)
    
    def validate_username(self, value):
        """Ensure username is unique"""
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("A user with this username already exists.")
        return value
    
    def validate_email(self, value):
        """Ensure email is unique"""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value
    
    def validate_staff_id(self, value):
        """Ensure staff_id is unique"""
        if FacilityStaff.objects.filter(staff_id=value).exists():
            raise serializers.ValidationError("A staff member with this ID already exists.")
        return value

class AssignRoleSerializer(serializers.Serializer):
    """Serializer for assigning roles to existing users"""
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    role = serializers.ChoiceField(choices=User.Role.choices)
    is_primary = serializers.BooleanField(default=False)
    assigned_reason = serializers.CharField(required=False, allow_blank=True)
    
    def validate(self, data):
        """Check if user already has this role"""
        user = data['user']
        role = data['role']
        
        if user.user_roles.filter(role=role, is_active=True).exists():
            raise serializers.ValidationError(f"User already has the {role} role.")
        
        return data

class GrantPermissionSerializer(serializers.Serializer):
    """Serializer for granting permissions to users"""
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    permission_code = serializers.CharField(max_length=100)
    is_granted = serializers.BooleanField(default=True)
    assigned_reason = serializers.CharField(required=False, allow_blank=True)
    expiry_date = serializers.DateTimeField(required=False, allow_null=True)
    
    def validate_permission_code(self, value):
        """Ensure permission exists"""
        from users.models import Permission
        if not Permission.objects.filter(code=value).exists():
            raise serializers.ValidationError("Permission with this code does not exist.")
        return value
    
    def validate(self, data):
        """Check if user already has this permission"""
        user = data['user']
        permission_code = data['permission_code']
        
        if user.individual_permissions.filter(permission__code=permission_code, is_active=True).exists():
            raise serializers.ValidationError(f"User already has the {permission_code} permission.")
        
        return data

class FacilityRoleVerificationRequestSerializer(serializers.Serializer):
    """Serializer for facility-specific role verification requests"""
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    requested_role = serializers.ChoiceField(choices=User.Role.choices)
    reason = serializers.CharField()
    additional_info = serializers.JSONField(required=False, default=dict)
    
    def validate(self, data):
        """Check if user already has a pending request for this role"""
        user = data['user']
        requested_role = data['requested_role']
        
        from users.models import RoleVerificationRequest
        if RoleVerificationRequest.objects.filter(
            user=user, 
            requested_role=requested_role, 
            status='pending'
        ).exists():
            raise serializers.ValidationError(f"User already has a pending request for {requested_role} role.")
        
        return data

class FacilityStaffApprovalSerializer(serializers.Serializer):
    """Serializer for approving/rejecting staff members"""
    action = serializers.ChoiceField(choices=['approve', 'reject'])
    verification_notes = serializers.CharField(required=False, allow_blank=True)
    rejection_reason = serializers.CharField(required=False, allow_blank=True)
    
    def validate(self, data):
        """Ensure rejection_reason is provided when rejecting"""
        if data['action'] == 'reject' and not data.get('rejection_reason'):
            raise serializers.ValidationError("Rejection reason is required when rejecting a staff member.")
        return data

class PatientListSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='user.get_full_name')
    emed_id = serializers.CharField(source='user.emed_id')
    last_visit = serializers.SerializerMethodField()

    class Meta:
        model = Patient
        fields = ['id', 'full_name', 'emed_id', 'blood_type', 'last_visit']

    def get_last_visit(self, obj):
        last_record = obj.medical_records.order_by('-visit_date').first()
        return last_record.visit_date if last_record else None 