from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import (
    HealthcareFacility, FacilityStaff, Patient, MedicalRecord, HealthMetric, 
    Appointment, Prescription, PrescriptionDispense, EmergencyContact, EmergencyPlan, SymptomLog
)

@admin.register(HealthcareFacility)
class HealthcareFacilityAdmin(admin.ModelAdmin):
    list_display = ['name', 'facility_id', 'facility_type', 'registration_status', 'city', 'region', 'staff_count', 'patient_count']
    list_filter = ['facility_type', 'registration_status', 'region', 'city', 'has_laboratory_services', 'has_pharmacy_services']
    search_fields = ['name', 'facility_id', 'administrator_name', 'address', 'city']
    readonly_fields = ['created_at', 'updated_at', 'last_audit_date']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Facility Identification', {
            'fields': ('facility_id', 'name', 'facility_type', 'registration_status')
        }),
        ('Contact Information', {
            'fields': ('address', 'city', 'region', 'postal_code', 'phone_number', 'email', 'website')
        }),
        ('Administrative Information', {
            'fields': ('administrator_name', 'administrator_contact', 'administrator_email', 'license_number', 'registration_date', 'capacity')
        }),
        ('Technical Capabilities', {
            'fields': ('has_electronic_records', 'has_laboratory_services', 'has_pharmacy_services', 'has_emergency_services', 'has_imaging_services')
        }),
        ('Network Integration', {
            'fields': ('is_connected_to_national_network', 'can_share_records', 'can_access_shared_records')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'last_audit_date'),
            'classes': ('collapse',)
        })
    )
    
    def staff_count(self, obj):
        return obj.get_staff_count()
    staff_count.short_description = 'Staff Count'
    
    def patient_count(self, obj):
        return obj.get_patient_count()
    patient_count.short_description = 'Patient Count'

@admin.register(FacilityStaff)
class FacilityStaffAdmin(admin.ModelAdmin):
    list_display = ['user_name', 'facility_name', 'role', 'staff_id', 'verification_status', 'is_active', 'assigned_date']
    list_filter = ['role', 'verification_status', 'is_active', 'facility__facility_type', 'assigned_date']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'facility__name', 'staff_id', 'license_number']
    readonly_fields = ['created_at', 'updated_at', 'assigned_date', 'verification_date']
    date_hierarchy = 'assigned_date'
    
    fieldsets = (
        ('Staff Identification', {
            'fields': ('user', 'facility', 'staff_id', 'role', 'is_primary_facility')
        }),
        ('Status & Verification', {
            'fields': ('is_active', 'verification_status', 'verified_by', 'verification_date', 'verification_notes')
        }),
        ('Professional Credentials', {
            'fields': ('license_number', 'specialization', 'qualifications')
        }),
        ('Assignment Details', {
            'fields': ('assigned_by', 'assigned_date', 'assignment_reason')
        }),
        ('Access Permissions', {
            'fields': ('can_create_records', 'can_access_shared_records', 'can_verify_other_staff', 'can_manage_facility')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'last_activity'),
            'classes': ('collapse',)
        })
    )
    
    def user_name(self, obj):
        if obj.user:
            return obj.user.get_full_name() or f"{obj.user.first_name} {obj.user.last_name}".strip() or obj.user.username
        return "No User"
    user_name.short_description = 'Staff Name'
    
    def facility_name(self, obj):
        if obj.facility:
            return obj.facility.name
        return "No Facility"
    facility_name.short_description = 'Facility'

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['user_full_name', 'blood_type', 'primary_facility_name', 'emergency_contact_name', 'emergency_contact_phone', 'data_sharing_consent', 'created_at']
    list_filter = ['blood_type', 'data_sharing_consent', 'emergency_access_consent', 'primary_facility__facility_type', 'created_at']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'emergency_contact_name', 'primary_facility__name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'blood_type', 'height', 'weight')
        }),
        ('Medical Information', {
            'fields': ('allergies', 'chronic_conditions', 'current_medications')
        }),
        ('Emergency Information', {
            'fields': ('emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relationship')
        }),
        ('Facility Registration', {
            'fields': ('primary_facility', 'registered_facilities')
        }),
        ('Consent & Privacy', {
            'fields': ('data_sharing_consent', 'emergency_access_consent')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def user_full_name(self, obj):
        if obj.user:
            return obj.user.get_full_name() or f"{obj.user.first_name} {obj.user.last_name}".strip() or obj.user.username
        return "No User"
    user_full_name.short_description = 'Patient Name'
    
    def primary_facility_name(self, obj):
        if obj.primary_facility:
            return obj.primary_facility.name
        return 'Not Assigned'
    primary_facility_name.short_description = 'Primary Facility'

@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display = ['title', 'patient_name', 'record_type', 'provider_name', 'originating_facility_name', 'sharing_level', 'visit_date', 'is_emergency_accessible']
    list_filter = ['record_type', 'sharing_level', 'is_emergency_accessible', 'requires_consent', 'visit_date', 'created_at']
    search_fields = ['title', 'patient__user__first_name', 'patient__user__last_name', 'provider_name', 'originating_facility__name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'visit_date'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'patient', 'record_type', 'title', 'description')
        }),
        ('Healthcare Provider', {
            'fields': ('provider_name', 'provider_id', 'originating_facility', 'created_by_staff')
        }),
        ('Clinical Information', {
            'fields': ('diagnosis', 'symptoms', 'treatment', 'notes')
        }),
        ('Cross-Facility Sharing', {
            'fields': ('shared_with_facilities', 'consent_for_sharing', 'sharing_level')
        }),
        ('Visit Information', {
            'fields': ('visit_date', 'attachments')
        }),
        ('Access Control', {
            'fields': ('is_emergency_accessible', 'requires_consent')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def patient_name(self, obj):
        if obj.patient and obj.patient.user:
            return obj.patient.user.get_full_name() or f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip() or obj.patient.user.username
        return "No Patient"
    patient_name.short_description = 'Patient Name'
    
    def originating_facility_name(self, obj):
        if obj.originating_facility:
            return obj.originating_facility.name
        return 'Unknown'
    originating_facility_name.short_description = 'Originating Facility'

@admin.register(HealthMetric)
class HealthMetricAdmin(admin.ModelAdmin):
    list_display = ['metric_type', 'patient_name', 'value_display', 'status', 'measured_at', 'recorded_by_name']
    list_filter = ['metric_type', 'status', 'measured_at']
    search_fields = ['patient__user__first_name', 'patient__user__last_name', 'recorded_by__first_name', 'recorded_by__last_name']
    readonly_fields = ['measured_at']
    date_hierarchy = 'measured_at'
    
    fieldsets = (
        ('Metric Information', {
            'fields': ('patient', 'metric_type', 'systolic', 'diastolic', 'value', 'unit')
        }),
        ('Status & Recording', {
            'fields': ('status', 'measured_at', 'recorded_by', 'notes')
        })
    )
    
    def patient_name(self, obj):
        if obj.patient and obj.patient.user:
            return obj.patient.user.get_full_name() or f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip() or obj.patient.user.username
        return "No Patient"
    patient_name.short_description = 'Patient Name'
    
    def value_display(self, obj):
        if obj.metric_type == 'blood_pressure' and obj.systolic and obj.diastolic:
            return f"{obj.systolic}/{obj.diastolic}"
        elif obj.value:
            return f"{obj.value} {obj.unit}"
        return "N/A"
    value_display.short_description = 'Value'
    
    def recorded_by_name(self, obj):
        if obj.recorded_by:
            return obj.recorded_by.get_full_name() or f"{obj.recorded_by.first_name} {obj.recorded_by.last_name}".strip() or obj.recorded_by.username
        return "N/A"
    recorded_by_name.short_description = 'Recorded By'

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['title', 'patient_name', 'appointment_type', 'doctor_name', 'scheduled_date', 'scheduled_time', 'status']
    list_filter = ['appointment_type', 'status', 'scheduled_date']
    search_fields = ['title', 'patient__user__first_name', 'patient__user__last_name', 'doctor_name', 'facility_name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'scheduled_date'
    
    fieldsets = (
        ('Appointment Details', {
            'fields': ('id', 'patient', 'title', 'description', 'appointment_type')
        }),
        ('Scheduling', {
            'fields': ('scheduled_date', 'scheduled_time', 'duration')
        }),
        ('Healthcare Provider', {
            'fields': ('doctor_name', 'doctor_id', 'facility_name')
        }),
        ('Status & Notes', {
            'fields': ('status', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def patient_name(self, obj):
        if obj.patient and obj.patient.user:
            return obj.patient.user.get_full_name() or f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip() or obj.patient.user.username
        return "No Patient"
    patient_name.short_description = 'Patient Name'

@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ['medication_name', 'patient_name', 'prescribed_by', 'prescribed_date', 'status', 'refills_remaining']
    list_filter = ['status', 'prescribed_date', 'expiry_date']
    search_fields = ['medication_name', 'patient__user__first_name', 'patient__user__last_name', 'prescribed_by']
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'prescribed_date'
    
    fieldsets = (
        ('Prescription Information', {
            'fields': ('id', 'patient', 'medical_record', 'medication_name', 'generic_name')
        }),
        ('Dosage Information', {
            'fields': ('dosage', 'frequency', 'duration', 'quantity')
        }),
        ('Prescription Details', {
            'fields': ('prescribed_by', 'prescribed_date', 'expiry_date', 'status', 'refills_remaining')
        }),
        ('Instructions & Warnings', {
            'fields': ('instructions', 'side_effects', 'contraindications')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def patient_name(self, obj):
        if obj.patient and obj.patient.user:
            return obj.patient.user.get_full_name() or f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip() or obj.patient.user.username
        return "No Patient"
    patient_name.short_description = 'Patient Name'

@admin.register(PrescriptionDispense)
class PrescriptionDispenseAdmin(admin.ModelAdmin):
    list_display = ['prescription_medication', 'patient_name', 'facility_name', 'quantity_dispensed', 'batch_number', 'dispensed_by_name', 'dispensed_at']
    list_filter = ['facility', 'dispensed_at']
    search_fields = ['prescription__medication_name', 'prescription__patient__user__first_name', 'prescription__patient__user__last_name', 'batch_number', 'dispensed_by_name']
    readonly_fields = ['dispensed_at']
    date_hierarchy = 'dispensed_at'

    fieldsets = (
        ('Dispense Event', {
            'fields': ('prescription', 'facility', 'quantity_dispensed', 'batch_number')
        }),
        ('Dispensing Staff', {
            'fields': ('dispensed_by', 'dispensed_by_name')
        }),
        ('Notes and Timestamp', {
            'fields': ('notes', 'dispensed_at')
        }),
    )

    def prescription_medication(self, obj):
        return obj.prescription.medication_name
    prescription_medication.short_description = 'Medication'

    def patient_name(self, obj):
        patient_user = obj.prescription.patient.user
        return patient_user.get_full_name() or patient_user.username
    patient_name.short_description = 'Patient'

    def facility_name(self, obj):
        return obj.facility.name
    facility_name.short_description = 'Facility'
@admin.register(EmergencyContact)
class EmergencyContactAdmin(admin.ModelAdmin):
    list_display = ['name', 'patient_name', 'relationship', 'phone_number', 'is_primary', 'can_access_medical_info']
    list_filter = ['is_primary', 'can_access_medical_info', 'relationship']
    search_fields = ['name', 'patient__user__first_name', 'patient__user__last_name', 'phone_number']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Contact Information', {
            'fields': ('patient', 'name', 'relationship', 'phone_number', 'email', 'address')
        }),
        ('Access Permissions', {
            'fields': ('is_primary', 'can_access_medical_info')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def patient_name(self, obj):
        if obj.patient and obj.patient.user:
            return obj.patient.user.get_full_name() or f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip() or obj.patient.user.username
        return "No Patient"
    patient_name.short_description = 'Patient Name'

@admin.register(EmergencyPlan)
class EmergencyPlanAdmin(admin.ModelAdmin):
    list_display = ['patient_name', 'blood_type', 'do_not_resuscitate', 'organ_donor', 'updated_at']
    list_filter = ['blood_type', 'do_not_resuscitate', 'organ_donor']
    search_fields = ['patient__user__first_name', 'patient__user__last_name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Patient Information', {
            'fields': ('patient', 'blood_type')
        }),
        ('Medical Information', {
            'fields': ('allergies', 'chronic_conditions', 'current_medications', 'recent_surgeries')
        }),
        ('Emergency Instructions', {
            'fields': ('emergency_instructions', 'do_not_resuscitate', 'organ_donor')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def patient_name(self, obj):
        if obj.patient and obj.patient.user:
            return obj.patient.user.get_full_name() or f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip() or obj.patient.user.username
        return "No Patient"
    patient_name.short_description = 'Patient Name'

@admin.register(SymptomLog)
class SymptomLogAdmin(admin.ModelAdmin):
    list_display = ['patient_name', 'symptoms_display', 'severity', 'logged_at']
    list_filter = ['severity', 'logged_at']
    search_fields = ['patient__user__first_name', 'patient__user__last_name', 'symptoms']
    readonly_fields = ['logged_at']
    date_hierarchy = 'logged_at'
    
    fieldsets = (
        ('Symptom Information', {
            'fields': ('patient', 'symptoms', 'severity', 'duration', 'description')
        }),
        ('Context', {
            'fields': ('triggers', 'medications_taken')
        }),
        ('AI Analysis', {
            'fields': ('ai_analysis', 'recommendations'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('logged_at',),
            'classes': ('collapse',)
        })
    )
    
    def patient_name(self, obj):
        if obj.patient and obj.patient.user:
            return obj.patient.user.get_full_name() or f"{obj.patient.user.first_name} {obj.patient.user.last_name}".strip() or obj.patient.user.username
        return "No Patient"
    patient_name.short_description = 'Patient Name'

    def symptoms_display(self, obj):
        if isinstance(obj.symptoms, list):
            return ', '.join(obj.symptoms[:3]) + ('...' if len(obj.symptoms) > 3 else '')
        return str(obj.symptoms)
    symptoms_display.short_description = 'Symptoms'

# AuditLog admin moved to users app to avoid conflicts
