from rest_framework import serializers
from .models import (
    Patient, MedicalRecord, HealthMetric, Appointment, Prescription,
    EmergencyContact, EmergencyPlan, SymptomLog, AuditLog
)
from users.models import User

class PatientSerializer(serializers.ModelSerializer):
    """Serializer for Patient model"""
    user_full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_phone = serializers.CharField(source='user.phone_number', read_only=True)
    
    class Meta:
        model = Patient
        fields = [
            'id', 'user', 'user_full_name', 'user_email', 'user_phone',
            'blood_type', 'height', 'weight', 'allergies', 'chronic_conditions',
            'current_medications', 'emergency_contact_name', 'emergency_contact_phone',
            'emergency_contact_relationship', 'data_sharing_consent',
            'emergency_access_consent', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class PatientCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new patients"""
    user_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Patient
        fields = [
            'user_id', 'blood_type', 'height', 'weight', 'allergies',
            'chronic_conditions', 'current_medications', 'emergency_contact_name',
            'emergency_contact_phone', 'emergency_contact_relationship',
            'data_sharing_consent', 'emergency_access_consent'
        ]
    
    def create(self, validated_data):
        user_id = validated_data.pop('user_id')
        user = User.objects.get(id=user_id)
        return Patient.objects.create(user=user, **validated_data)

class MedicalRecordSerializer(serializers.ModelSerializer):
    """Serializer for MedicalRecord model"""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    record_type_display = serializers.CharField(source='get_record_type_display', read_only=True)
    
    class Meta:
        model = MedicalRecord
        fields = [
            'id', 'patient', 'patient_name', 'record_type', 'record_type_display',
            'title', 'description', 'provider_name', 'provider_id', 'facility_name',
            'diagnosis', 'symptoms', 'treatment', 'notes', 'visit_date',
            'attachments', 'is_emergency_accessible', 'requires_consent',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class HealthMetricSerializer(serializers.ModelSerializer):
    """Serializer for HealthMetric model"""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    metric_type_display = serializers.CharField(source='get_metric_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    recorded_by_name = serializers.CharField(source='recorded_by.get_full_name', read_only=True)
    
    class Meta:
        model = HealthMetric
        fields = [
            'id', 'patient', 'patient_name', 'metric_type', 'metric_type_display',
            'systolic', 'diastolic', 'value', 'unit', 'status', 'status_display',
            'measured_at', 'recorded_by', 'recorded_by_name', 'notes'
        ]
        read_only_fields = ['id']

class AppointmentSerializer(serializers.ModelSerializer):
    """Serializer for Appointment model"""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    appointment_type_display = serializers.CharField(source='get_appointment_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Appointment
        fields = [
            'id', 'patient', 'patient_name', 'title', 'description',
            'appointment_type', 'appointment_type_display', 'scheduled_date',
            'scheduled_time', 'duration', 'doctor_name', 'doctor_id',
            'facility_name', 'status', 'status_display', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class PrescriptionSerializer(serializers.ModelSerializer):
    """Serializer for Prescription model"""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Prescription
        fields = [
            'id', 'patient', 'patient_name', 'medical_record', 'medication_name',
            'generic_name', 'dosage', 'frequency', 'duration', 'quantity',
            'prescribed_by', 'prescribed_date', 'expiry_date', 'status',
            'status_display', 'refills_remaining', 'instructions', 'side_effects',
            'contraindications', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class EmergencyContactSerializer(serializers.ModelSerializer):
    """Serializer for EmergencyContact model"""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    
    class Meta:
        model = EmergencyContact
        fields = [
            'id', 'patient', 'patient_name', 'name', 'relationship',
            'phone_number', 'email', 'address', 'is_primary',
            'can_access_medical_info', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class EmergencyPlanSerializer(serializers.ModelSerializer):
    """Serializer for EmergencyPlan model"""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    
    class Meta:
        model = EmergencyPlan
        fields = [
            'id', 'patient', 'patient_name', 'blood_type', 'allergies',
            'chronic_conditions', 'emergency_instructions', 'do_not_resuscitate',
            'organ_donor', 'current_medications', 'recent_surgeries',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class SymptomLogSerializer(serializers.ModelSerializer):
    """Serializer for SymptomLog model"""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    
    class Meta:
        model = SymptomLog
        fields = [
            'id', 'patient', 'patient_name', 'symptoms', 'severity',
            'severity_display', 'duration', 'description', 'triggers',
            'medications_taken', 'ai_analysis', 'recommendations', 'logged_at'
        ]
        read_only_fields = ['id', 'logged_at']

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

class AuditLogSerializer(serializers.ModelSerializer):
    """Serializer for AuditLog model"""
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    action_display = serializers.CharField(source='get_action_display', read_only=True)
    
    class Meta:
        model = AuditLog
        fields = [
            'id', 'user', 'user_name', 'session_id', 'ip_address',
            'user_agent', 'action', 'action_display', 'resource_type',
            'resource_id', 'description', 'details', 'timestamp'
        ]
        read_only_fields = ['id', 'timestamp']

class PatientDashboardSerializer(serializers.Serializer):
    """Serializer for patient dashboard data"""
    patient = PatientSerializer()
    recent_appointments = AppointmentSerializer(many=True)
    active_prescriptions = PrescriptionSerializer(many=True)
    recent_health_metrics = HealthMetricSerializer(many=True)
    emergency_plan = EmergencyPlanSerializer()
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