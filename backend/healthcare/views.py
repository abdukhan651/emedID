from rest_framework import status, generics, viewsets
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from django.db.models import Q, Count
from django.utils import timezone
from datetime import datetime, timedelta
import json

from .models import (
    Patient, MedicalRecord, HealthMetric, Appointment, Prescription,
    EmergencyContact, EmergencyPlan, SymptomLog, AuditLog
)
from users.models import User
from .serializers import (
    PatientSerializer, PatientCreateSerializer, MedicalRecordSerializer,
    HealthMetricSerializer, AppointmentSerializer, PrescriptionSerializer,
    EmergencyContactSerializer, EmergencyPlanSerializer, SymptomLogSerializer,
    SymptomAnalysisRequestSerializer, SymptomAnalysisResponseSerializer,
    HealthRecommendationSerializer, MedicationInteractionSerializer,
    PatientDashboardSerializer, EmergencyAccessSerializer, AuditLogSerializer
)
from .services import AIHealthService, EmergencyService, AuditService

class PatientViewSet(viewsets.ModelViewSet):
    """ViewSet for patient management"""
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = PageNumberPagination
    
    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.PATIENT:
            return Patient.objects.filter(user=user)
        elif user.role in [User.Role.DOCTOR, User.Role.NURSE, User.Role.ADMIN]:
            return Patient.objects.all()
        return Patient.objects.none()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return PatientCreateSerializer
        return PatientSerializer
    
    @action(detail=True, methods=['get'])
    def dashboard(self, request, pk=None):
        """Get patient dashboard data"""
        patient = self.get_object()
        
        # Get recent data
        recent_appointments = patient.appointments.filter(
            scheduled_date__gte=timezone.now().date()
        ).order_by('scheduled_date')[:5]
        
        active_prescriptions = patient.prescriptions.filter(
            status='active'
        ).order_by('-prescribed_date')[:5]
        
        recent_health_metrics = patient.health_metrics.order_by('-measured_at')[:10]
        
        # Counts
        upcoming_appointments_count = patient.appointments.filter(
            scheduled_date__gte=timezone.now().date(),
            status__in=['scheduled', 'confirmed']
        ).count()
        
        overdue_medications_count = patient.prescriptions.filter(
            status='active',
            expiry_date__lt=timezone.now().date()
        ).count()
        
        # Health alerts
        health_alerts = []
        critical_metrics = patient.health_metrics.filter(status='critical').order_by('-measured_at')[:3]
        for metric in critical_metrics:
            health_alerts.append(f"Critical {metric.metric_type}: {metric.value} {metric.unit}")
        
        dashboard_data = {
            'patient': PatientSerializer(patient).data,
            'recent_appointments': AppointmentSerializer(recent_appointments, many=True).data,
            'active_prescriptions': PrescriptionSerializer(active_prescriptions, many=True).data,
            'recent_health_metrics': HealthMetricSerializer(recent_health_metrics, many=True).data,
            'emergency_plan': EmergencyPlanSerializer(patient.emergency_plan).data if hasattr(patient, 'emergency_plan') else None,
            'upcoming_appointments_count': upcoming_appointments_count,
            'overdue_medications_count': overdue_medications_count,
            'health_alerts': health_alerts
        }
        
        return Response(dashboard_data)

class MedicalRecordViewSet(viewsets.ModelViewSet):
    """ViewSet for medical records"""
    serializer_class = MedicalRecordSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = PageNumberPagination
    
    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.PATIENT:
            return MedicalRecord.objects.filter(patient__user=user)
        elif user.role in [User.Role.DOCTOR, User.Role.NURSE, User.Role.ADMIN]:
            return MedicalRecord.objects.all()
        return MedicalRecord.objects.none()
    
    def perform_create(self, serializer):
        record = serializer.save()
        AuditService.log_action(
            user=self.request.user,
            action='create',
            resource_type='medical_record',
            resource_id=str(record.id),
            description=f"Created medical record: {record.title}",
            ip_address=self.request.META.get('REMOTE_ADDR'),
            user_agent=self.request.META.get('HTTP_USER_AGENT', '')
        )
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search medical records"""
        query = request.query_params.get('q', '')
        record_type = request.query_params.get('type', '')
        
        queryset = self.get_queryset()
        
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(diagnosis__icontains=query) |
                Q(symptoms__icontains=query)
            )
        
        if record_type:
            queryset = queryset.filter(record_type=record_type)
        
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)

class HealthMetricViewSet(viewsets.ModelViewSet):
    """ViewSet for health metrics"""
    serializer_class = HealthMetricSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.PATIENT:
            return HealthMetric.objects.filter(patient__user=user)
        elif user.role in [User.Role.DOCTOR, User.Role.NURSE, User.Role.ADMIN]:
            return HealthMetric.objects.all()
        return HealthMetric.objects.none()
    
    def perform_create(self, serializer):
        metric = serializer.save(recorded_by=self.request.user)
        AuditService.log_action(
            user=self.request.user,
            action='create',
            resource_type='health_metric',
            resource_id=str(metric.id),
            description=f"Recorded {metric.metric_type}: {metric.value} {metric.unit}",
            ip_address=self.request.META.get('REMOTE_ADDR'),
            user_agent=self.request.META.get('HTTP_USER_AGENT', '')
        )
    
    @action(detail=False, methods=['get'])
    def trends(self, request):
        """Get health metric trends"""
        metric_type = request.query_params.get('type', '')
        days = int(request.query_params.get('days', 30))
        
        queryset = self.get_queryset()
        
        if metric_type:
            queryset = queryset.filter(metric_type=metric_type)
        
        # Get metrics from last N days
        start_date = timezone.now() - timedelta(days=days)
        queryset = queryset.filter(measured_at__gte=start_date)
        
        # Group by date and get averages
        trends = []
        for metric in queryset.order_by('measured_at'):
            trends.append({
                'date': metric.measured_at.date(),
                'value': float(metric.value) if metric.value else None,
                'systolic': metric.systolic,
                'diastolic': metric.diastolic,
                'status': metric.status
            })
        
        return Response(trends)

class AppointmentViewSet(viewsets.ModelViewSet):
    """ViewSet for appointments"""
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = PageNumberPagination
    
    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.PATIENT:
            return Appointment.objects.filter(patient__user=user)
        elif user.role in [User.Role.DOCTOR, User.Role.NURSE, User.Role.ADMIN]:
            return Appointment.objects.all()
        return Appointment.objects.none()
    
    @action(detail=False, methods=['get'])
    def available_slots(self, request):
        """Get available appointment slots"""
        date = request.query_params.get('date')
        doctor_id = request.query_params.get('doctor_id')
        
        if not date:
            return Response({'error': 'Date parameter required'}, status=400)
        
        # Mock available slots (in real app, this would check actual availability)
        available_slots = [
            '09:00', '09:30', '10:00', '10:30', '11:00', '11:30',
            '14:00', '14:30', '15:00', '15:30', '16:00', '16:30'
        ]
        
        return Response({
            'date': date,
            'available_slots': available_slots
        })

class PrescriptionViewSet(viewsets.ModelViewSet):
    """ViewSet for prescriptions"""
    serializer_class = PrescriptionSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = PageNumberPagination
    
    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.PATIENT:
            return Prescription.objects.filter(patient__user=user)
        elif user.role in [User.Role.DOCTOR, User.Role.NURSE, User.Role.ADMIN, User.Role.PHARMACIST]:
            return Prescription.objects.all()
        return Prescription.objects.none()
    
    @action(detail=True, methods=['post'])
    def refill_request(self, request, pk=None):
        """Request prescription refill"""
        prescription = self.get_object()
        
        if prescription.refills_remaining <= 0:
            return Response({'error': 'No refills remaining'}, status=400)
        
        prescription.refills_remaining -= 1
        prescription.save()
        
        AuditService.log_action(
            user=request.user,
            action='update',
            resource_type='prescription',
            resource_id=str(prescription.id),
            description=f"Refill requested for {prescription.medication_name}",
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return Response({'message': 'Refill request submitted successfully'})

class EmergencyContactViewSet(viewsets.ModelViewSet):
    """ViewSet for emergency contacts"""
    serializer_class = EmergencyContactSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.PATIENT:
            return EmergencyContact.objects.filter(patient__user=user)
        elif user.role in [User.Role.DOCTOR, User.Role.NURSE, User.Role.ADMIN]:
            return EmergencyContact.objects.all()
        return EmergencyContact.objects.none()

class EmergencyPlanViewSet(viewsets.ModelViewSet):
    """ViewSet for emergency plans"""
    serializer_class = EmergencyPlanSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.PATIENT:
            return EmergencyPlan.objects.filter(patient__user=user)
        elif user.role in [User.Role.DOCTOR, User.Role.NURSE, User.Role.ADMIN]:
            return EmergencyPlan.objects.all()
        return EmergencyPlan.objects.none()

class SymptomLogViewSet(viewsets.ModelViewSet):
    """ViewSet for symptom logs"""
    serializer_class = SymptomLogSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.role == User.Role.PATIENT:
            return SymptomLog.objects.filter(patient__user=user)
        elif user.role in [User.Role.DOCTOR, User.Role.NURSE, User.Role.ADMIN]:
            return SymptomLog.objects.all()
        return SymptomLog.objects.none()

# AI Health Analysis Views
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def analyze_symptoms(request):
    """Analyze symptoms using AI"""
    serializer = SymptomAnalysisRequestSerializer(data=request.data)
    if serializer.is_valid():
        symptoms_data = serializer.validated_data
        
        # Use AI service to analyze symptoms
        ai_service = AIHealthService()
        analysis_result = ai_service.analyze_symptoms(symptoms_data)
        
        # Log the symptom analysis
        if request.user.role == User.Role.PATIENT:
            patient = Patient.objects.get(user=request.user)
            SymptomLog.objects.create(
                patient=patient,
                symptoms=symptoms_data['symptoms'],
                severity=symptoms_data['severity'],
                duration=symptoms_data.get('duration', ''),
                description=symptoms_data.get('description', ''),
                ai_analysis=analysis_result
            )
        
        return Response(analysis_result)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_health_recommendations(request):
    """Get personalized health recommendations"""
    user = request.user
    
    if user.role != User.Role.PATIENT:
        return Response({'error': 'Only patients can access health recommendations'}, status=403)
    
    try:
        patient = Patient.objects.get(user=user)
        ai_service = AIHealthService()
        recommendations = ai_service.get_health_recommendations(patient)
        
        return Response(recommendations)
    except Patient.DoesNotExist:
        return Response({'error': 'Patient profile not found'}, status=404)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def check_medication_interactions(request):
    """Check for medication interactions"""
    medications = request.data.get('medications', [])
    
    if not medications:
        return Response({'error': 'Medications list required'}, status=400)
    
    ai_service = AIHealthService()
    interactions = ai_service.check_medication_interactions(medications)
    
    return Response(interactions)

# Emergency Access Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def emergency_access(request, patient_id):
    """Emergency access to patient critical information"""
    try:
        patient = Patient.objects.get(id=patient_id)
        
        # Check if user has emergency access permission
        user = request.user
        if user.role not in [User.Role.DOCTOR, User.Role.NURSE, User.Role.ADMIN]:
            return Response({'error': 'Unauthorized'}, status=403)
        
        # Get emergency plan
        emergency_plan = EmergencyPlan.objects.get(patient=patient)
        emergency_contacts = EmergencyContact.objects.filter(patient=patient, is_primary=True)
        
        emergency_data = {
            'patient_name': patient.user.get_full_name(),
            'blood_type': emergency_plan.blood_type,
            'allergies': emergency_plan.allergies,
            'chronic_conditions': emergency_plan.chronic_conditions,
            'current_medications': emergency_plan.current_medications,
            'emergency_contacts': EmergencyContactSerializer(emergency_contacts, many=True).data,
            'emergency_instructions': emergency_plan.emergency_instructions,
            'do_not_resuscitate': emergency_plan.do_not_resuscitate,
            'organ_donor': emergency_plan.organ_donor
        }
        
        # Log emergency access
        AuditService.log_action(
            user=user,
            action='access',
            resource_type='emergency_plan',
            resource_id=str(patient.id),
            description=f"Emergency access to {patient.user.get_full_name()}'s critical information",
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return Response(emergency_data)
        
    except (Patient.DoesNotExist, EmergencyPlan.DoesNotExist):
        return Response({'error': 'Patient or emergency plan not found'}, status=404)

# Audit Views
@api_view(['GET'])
@permission_classes([IsAdminUser])
def audit_logs(request):
    """Get audit logs (admin only)"""
    logs = AuditLog.objects.all().order_by('-timestamp')
    
    # Filter by user if provided
    user_id = request.query_params.get('user_id')
    if user_id:
        logs = logs.filter(user_id=user_id)
    
    # Filter by action if provided
    action = request.query_params.get('action')
    if action:
        logs = logs.filter(action=action)
    
    # Paginate
    paginator = PageNumberPagination()
    paginated_logs = paginator.paginate_queryset(logs, request)
    
    serializer = AuditLogSerializer(paginated_logs, many=True)
    return paginator.get_paginated_response(serializer.data)

# Pharmacy Views
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_prescription(request):
    """Verify prescription for pharmacy"""
    prescription_id = request.data.get('prescription_id')
    
    if not prescription_id:
        return Response({'error': 'Prescription ID required'}, status=400)
    
    try:
        prescription = Prescription.objects.get(id=prescription_id)
        
        # Check if prescription is valid
        if prescription.status != 'active':
            return Response({'error': 'Prescription is not active'}, status=400)
        
        if prescription.expiry_date and prescription.expiry_date < timezone.now().date():
            return Response({'error': 'Prescription has expired'}, status=400)
        
        # Log verification
        AuditService.log_action(
            user=request.user,
            action='access',
            resource_type='prescription',
            resource_id=str(prescription.id),
            description=f"Prescription verified by pharmacy for {prescription.medication_name}",
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return Response({
            'valid': True,
            'prescription': PrescriptionSerializer(prescription).data
        })
        
    except Prescription.DoesNotExist:
        return Response({'error': 'Prescription not found'}, status=404)

# Add these new provider-specific views at the end of the file

# Provider Dashboard Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def provider_dashboard_stats(request):
    """Get provider dashboard statistics"""
    user = request.user
    
    if user.role not in [User.Role.DOCTOR, User.Role.NURSE]:
        return Response({'error': 'Unauthorized'}, status=403)
    
    # Get today's date
    today = timezone.now().date()
    
    # Today's appointments
    today_appointments = Appointment.objects.filter(
        scheduled_date=today,
        doctor_name__icontains=user.get_full_name()
    )
    
    # Active cases (patients with recent visits)
    active_cases = MedicalRecord.objects.filter(
        provider_name__icontains=user.get_full_name(),
        visit_date__gte=today - timedelta(days=30)
    ).values('patient').distinct().count()
    
    # Pending lab results (mock data for now)
    pending_lab_results = 8  # This would come from lab results model
    
    # Weekly prescriptions
    week_start = today - timedelta(days=today.weekday())
    weekly_prescriptions = Prescription.objects.filter(
        prescribed_by__icontains=user.get_full_name(),
        prescribed_date__gte=week_start
    ).count()
    
    return Response({
        'today_patients': today_appointments.count(),
        'pending_appointments': today_appointments.filter(status='pending').count(),
        'active_cases': active_cases,
        'pending_lab_results': pending_lab_results,
        'weekly_prescriptions': weekly_prescriptions
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def provider_patient_search(request):
    """Search patients for providers"""
    user = request.user
    
    if user.role not in [User.Role.DOCTOR, User.Role.NURSE, User.Role.ADMIN]:
        return Response({'error': 'Unauthorized'}, status=403)
    
    query = request.query_params.get('q', '')
    consent_verified = request.query_params.get('consent_verified', 'true') == 'true'
    
    # Base queryset - all patients for admin, filtered for doctors
    if user.role == User.Role.ADMIN:
        patients = Patient.objects.all()
    else:
        # For doctors/nurses, get patients they've treated
        patients = Patient.objects.filter(
            medical_records__provider_name__icontains=user.get_full_name()
        ).distinct()
    
    # Apply search filter
    if query:
        patients = patients.filter(
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(user__phone_number__icontains=query) |
            Q(user__fayda_id__icontains=query)
        )
    
    # Apply consent filter
    if consent_verified:
        patients = patients.filter(data_sharing_consent=True)
    
    # Paginate results
    paginator = PageNumberPagination()
    paginated_patients = paginator.paginate_queryset(patients, request)
    
    serializer = PatientSerializer(paginated_patients, many=True)
    return paginator.get_paginated_response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def provider_recent_patients(request):
    """Get recent patients for provider"""
    user = request.user
    
    if user.role not in [User.Role.DOCTOR, User.Role.NURSE]:
        return Response({'error': 'Unauthorized'}, status=403)
    
    # Get recent patients (last 30 days)
    recent_patients = Patient.objects.filter(
        medical_records__provider_name__icontains=user.get_full_name(),
        medical_records__visit_date__gte=timezone.now().date() - timedelta(days=30)
    ).distinct()[:10]
    
    # Add additional data for each patient
    patient_data = []
    for patient in recent_patients:
        latest_record = patient.medical_records.filter(
            provider_name__icontains=user.get_full_name()
        ).order_by('-visit_date').first()
        
        patient_data.append({
            'id': patient.id,
            'name': patient.user.get_full_name(),
            'age': (timezone.now().date() - patient.user.date_of_birth).days // 365 if patient.user.date_of_birth else None,
            'last_visit': latest_record.visit_date if latest_record else None,
            'condition': latest_record.diagnosis if latest_record else 'No recent visits',
            'status': 'stable'  # This would be calculated based on health metrics
        })
    
    return Response(patient_data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def provider_today_schedule(request):
    """Get today's schedule for provider"""
    user = request.user
    
    if user.role not in [User.Role.DOCTOR, User.Role.NURSE]:
        return Response({'error': 'Unauthorized'}, status=403)
    
    today = timezone.now().date()
    appointments = Appointment.objects.filter(
        scheduled_date=today,
        doctor_name__icontains=user.get_full_name()
    ).order_by('scheduled_time')
    
    schedule_data = []
    for appointment in appointments:
        schedule_data.append({
            'time': appointment.scheduled_time.strftime('%H:%M'),
            'patient': appointment.patient.user.get_full_name(),
            'type': appointment.appointment_type.replace('_', ' ').title(),
            'status': appointment.status,
            'id': appointment.id
        })
    
    return Response(schedule_data)

# Lab Results Management
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_lab_result(request):
    """Create new lab result"""
    user = request.user
    
    if user.role not in [User.Role.DOCTOR, User.Role.NURSE, User.Role.ADMIN]:
        return Response({'error': 'Unauthorized'}, status=403)
    
    # Create lab result as medical record
    patient_id = request.data.get('patient_id')
    test_name = request.data.get('test_name')
    results = request.data.get('results')
    notes = request.data.get('notes', '')
    
    try:
        patient = Patient.objects.get(id=patient_id)
        
        lab_record = MedicalRecord.objects.create(
            patient=patient,
            record_type='lab_result',
            title=f"Lab Result: {test_name}",
            description=f"Laboratory test results for {test_name}",
            provider_name=user.get_full_name(),
            facility_name=request.data.get('facility_name', ''),
            diagnosis=results,
            notes=notes,
            visit_date=timezone.now().date(),
            is_emergency_accessible=True
        )
        
        # Log the action
        AuditService.log_action(
            user=user,
            action='create',
            resource_type='lab_result',
            resource_id=str(lab_record.id),
            description=f"Created lab result for {patient.user.get_full_name()}",
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return Response(MedicalRecordSerializer(lab_record).data)
        
    except Patient.DoesNotExist:
        return Response({'error': 'Patient not found'}, status=404)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def pending_lab_results(request):
    """Get pending lab results for provider"""
    user = request.user
    
    if user.role not in [User.Role.DOCTOR, User.Role.NURSE]:
        return Response({'error': 'Unauthorized'}, status=403)
    
    # Get lab results that need review (mock implementation)
    pending_results = MedicalRecord.objects.filter(
        record_type='lab_result',
        provider_name__icontains=user.get_full_name(),
        created_at__gte=timezone.now() - timedelta(days=7)
    ).order_by('-created_at')
    
    serializer = MedicalRecordSerializer(pending_results, many=True)
    return Response(serializer.data)

# Enhanced Visit Record Management
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_visit_record(request):
    """Create new visit record"""
    user = request.user
    
    if user.role not in [User.Role.DOCTOR, User.Role.NURSE]:
        return Response({'error': 'Unauthorized'}, status=403)
    
    patient_id = request.data.get('patient_id')
    visit_type = request.data.get('visit_type')
    chief_complaint = request.data.get('chief_complaint')
    symptoms = request.data.get('symptoms')
    vital_signs = request.data.get('vital_signs', {})
    examination = request.data.get('examination')
    diagnosis = request.data.get('diagnosis')
    treatment = request.data.get('treatment')
    medications = request.data.get('medications', [])
    follow_up = request.data.get('follow_up')
    notes = request.data.get('notes')
    
    try:
        patient = Patient.objects.get(id=patient_id)
        
        # Create visit record
        visit_record = MedicalRecord.objects.create(
            patient=patient,
            record_type='consultation',
            title=f"{visit_type} - {patient.user.get_full_name()}",
            description=chief_complaint,
            provider_name=user.get_full_name(),
            facility_name=request.data.get('facility_name', ''),
            diagnosis=diagnosis,
            symptoms=symptoms,
            treatment=treatment,
            notes=notes,
            visit_date=timezone.now().date(),
            is_emergency_accessible=True
        )
        
        # Record vital signs as health metrics
        if vital_signs.get('blood_pressure'):
            bp_parts = vital_signs['blood_pressure'].split('/')
            if len(bp_parts) == 2:
                HealthMetric.objects.create(
                    patient=patient,
                    metric_type='blood_pressure',
                    systolic=int(bp_parts[0]),
                    diastolic=int(bp_parts[1]),
                    status='normal',  # This would be calculated
                    measured_at=timezone.now(),
                    recorded_by=user,
                    notes=f"Recorded during {visit_type}"
                )
        
        # Create prescriptions if medications provided
        for med in medications:
            if med.get('name') and med.get('dosage'):
                Prescription.objects.create(
                    patient=patient,
                    medical_record=visit_record,
                    medication_name=med['name'],
                    dosage=med['dosage'],
                    frequency=med.get('frequency', ''),
                    duration=med.get('duration', ''),
                    quantity=med.get('quantity', ''),
                    prescribed_by=user.get_full_name(),
                    prescribed_date=timezone.now().date(),
                    status='active',
                    instructions=med.get('instructions', ''),
                    refills_remaining=med.get('refills', 0)
                )
        
        # Log the action
        AuditService.log_action(
            user=user,
            action='create',
            resource_type='visit_record',
            resource_id=str(visit_record.id),
            description=f"Created visit record for {patient.user.get_full_name()}",
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return Response(MedicalRecordSerializer(visit_record).data)
        
    except Patient.DoesNotExist:
        return Response({'error': 'Patient not found'}, status=404)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def provider_visit_records(request):
    """Get visit records for provider"""
    user = request.user
    
    if user.role not in [User.Role.DOCTOR, User.Role.NURSE]:
        return Response({'error': 'Unauthorized'}, status=403)
    
    visit_records = MedicalRecord.objects.filter(
        record_type='consultation',
        provider_name__icontains=user.get_full_name()
    ).order_by('-visit_date')
    
    # Apply filters
    patient_id = request.query_params.get('patient_id')
    if patient_id:
        visit_records = visit_records.filter(patient_id=patient_id)
    
    date_from = request.query_params.get('date_from')
    if date_from:
        visit_records = visit_records.filter(visit_date__gte=date_from)
    
    # Paginate results
    paginator = PageNumberPagination()
    paginated_records = paginator.paginate_queryset(visit_records, request)
    
    serializer = MedicalRecordSerializer(paginated_records, many=True)
    return paginator.get_paginated_response(serializer.data)
