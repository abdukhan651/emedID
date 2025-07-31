from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import (
    Patient, MedicalRecord, HealthMetric, Appointment, Prescription,
    EmergencyContact, EmergencyPlan, SymptomLog, AuditLog
)

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['user_full_name', 'blood_type', 'emergency_contact_name', 'emergency_contact_phone', 'data_sharing_consent', 'created_at']
    list_filter = ['blood_type', 'data_sharing_consent', 'emergency_access_consent', 'created_at']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'emergency_contact_name']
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
        ('Consent & Privacy', {
            'fields': ('data_sharing_consent', 'emergency_access_consent')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def user_full_name(self, obj):
        return obj.user.get_full_name()
    user_full_name.short_description = 'Patient Name'

@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display = ['title', 'patient_name', 'record_type', 'provider_name', 'facility_name', 'visit_date', 'is_emergency_accessible']
    list_filter = ['record_type', 'is_emergency_accessible', 'requires_consent', 'visit_date', 'created_at']
    search_fields = ['title', 'patient__user__first_name', 'patient__user__last_name', 'provider_name', 'facility_name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'visit_date'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'patient', 'record_type', 'title', 'description')
        }),
        ('Healthcare Provider', {
            'fields': ('provider_name', 'provider_id', 'facility_name')
        }),
        ('Clinical Information', {
            'fields': ('diagnosis', 'symptoms', 'treatment', 'notes')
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
        return obj.patient.user.get_full_name()
    patient_name.short_description = 'Patient Name'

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
        return obj.patient.user.get_full_name()
    patient_name.short_description = 'Patient Name'
    
    def value_display(self, obj):
        if obj.metric_type == 'blood_pressure' and obj.systolic and obj.diastolic:
            return f"{obj.systolic}/{obj.diastolic}"
        elif obj.value:
            return f"{obj.value} {obj.unit}"
        return "N/A"
    value_display.short_description = 'Value'
    
    def recorded_by_name(self, obj):
        return obj.recorded_by.get_full_name() if obj.recorded_by else "N/A"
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
        return obj.patient.user.get_full_name()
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
        return obj.patient.user.get_full_name()
    patient_name.short_description = 'Patient Name'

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
        return obj.patient.user.get_full_name()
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
        return obj.patient.user.get_full_name()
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
        return obj.patient.user.get_full_name()
    patient_name.short_description = 'Patient Name'
    
    def symptoms_display(self, obj):
        if isinstance(obj.symptoms, list):
            return ', '.join(obj.symptoms[:3]) + ('...' if len(obj.symptoms) > 3 else '')
        return str(obj.symptoms)
    symptoms_display.short_description = 'Symptoms'

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['user_name', 'action', 'resource_type', 'resource_id', 'timestamp', 'ip_address']
    list_filter = ['action', 'resource_type', 'timestamp']
    search_fields = ['user__first_name', 'user__last_name', 'description', 'ip_address']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'session_id', 'ip_address', 'user_agent')
        }),
        ('Action Details', {
            'fields': ('action', 'resource_type', 'resource_id', 'description')
        }),
        ('Additional Information', {
            'fields': ('details',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('timestamp',),
            'classes': ('collapse',)
        })
    )
    
    def user_name(self, obj):
        return obj.user.get_full_name()
    user_name.short_description = 'User'
    
    def has_add_permission(self, request):
        return False  # Audit logs should only be created automatically
    
    def has_change_permission(self, request, obj=None):
        return False  # Audit logs should not be modified
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser  # Only superusers can delete audit logs
