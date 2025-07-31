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
