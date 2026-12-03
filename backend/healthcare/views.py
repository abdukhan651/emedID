from rest_framework import status, generics, viewsets
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from django.db.models import Q, Count
from django.utils import timezone
from datetime import datetime, timedelta
import json
from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from django.core.exceptions import ValidationError as DjangoValidationError

from .models import (
    HealthcareFacility, FacilityStaff, Patient, MedicalRecord, HealthMetric, 
    Appointment, Prescription, EmergencyContact, EmergencyPlan, SymptomLog
)
from users.models import User
from .models import PrescriptionDispense
from .serializers import (
    HealthcareFacilitySerializer, HealthcareFacilityCreateSerializer, HealthcareFacilityUpdateSerializer,
    FacilityStaffSerializer, FacilityStaffCreateSerializer, FacilityStaffUpdateSerializer, StaffVerificationSerializer,
    PatientSerializer, MedicalRecordSerializer, MedicalRecordCreateSerializer,
    CrossFacilityAccessRequestSerializer, CrossFacilityAccessResponseSerializer, FacilityStatisticsSerializer,
    HealthMetricSerializer, AppointmentSerializer, PrescriptionSerializer, 
    EmergencyContactSerializer, EmergencyPlanSerializer, SymptomLogSerializer,
    SymptomAnalysisRequestSerializer, SymptomAnalysisResponseSerializer,
    HealthRecommendationSerializer, MedicationInteractionSerializer,
    PatientDashboardSerializer, EmergencyAccessSerializer,
    CreateStaffMemberSerializer, AssignRoleSerializer, GrantPermissionSerializer,
    FacilityRoleVerificationRequestSerializer, FacilityStaffApprovalSerializer, PatientListSerializer
)
from .serializers import (
    PrescriptionDispenseSerializer, PrescriptionDispenseHistorySerializer,
    PrescriptionDispenseRequestSerializer
)
from rest_framework.views import APIView
from .services import AIHealthService, EmergencyService, FaydaQRService
from .services import PrescriptionDispenseService
from users.services import AuditService, EmergencyAccessService
from users.decorators import audit_log, audit_data_access

User = get_user_model()

# Healthcare Facility Views
class HealthcareFacilityViewSet(viewsets.ModelViewSet):
    """API endpoint for healthcare facility management"""
    queryset = HealthcareFacility.objects.all()
    serializer_class = HealthcareFacilitySerializer
    pagination_class = PageNumberPagination
    
    def get_serializer_class(self):
        if self.action == 'create':
            return HealthcareFacilityCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return HealthcareFacilityUpdateSerializer
        return HealthcareFacilitySerializer
    
    @audit_log(action='facility_list', severity='low')
    def list(self, request, *args, **kwargs):
        """List healthcare facilities with filtering"""
        queryset = self.get_queryset()
        
        # Filter by facility type
        facility_type = request.query_params.get('facility_type')
        if facility_type:
            queryset = queryset.filter(facility_type=facility_type)
        
        # Filter by registration status
        status = request.query_params.get('status')
        if status:
            queryset = queryset.filter(registration_status=status)
        
        # Filter by region/city
        region = request.query_params.get('region')
        if region:
            queryset = queryset.filter(region__icontains=region)
        
        city = request.query_params.get('city')
        if city:
            queryset = queryset.filter(city__icontains=city)
        
        # Search by name or facility_id
        search = request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(facility_id__icontains=search)
            )
        
        # Order by
        ordering = request.query_params.get('ordering', 'name')
        queryset = queryset.order_by(ordering)
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            response_data = self.get_paginated_response(serializer.data)
            response_data.data = {
                'success': True,
                'data': response_data.data['results'],
                'count': response_data.data['count'],
                'next': response_data.data['next'],
                'previous': response_data.data['previous'],
            }
            return response_data
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'count': queryset.count(),
        })
    
    @audit_log(action='facility_create', severity='medium')
    def create(self, request, *args, **kwargs):
        """Create a new healthcare facility"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        facility = serializer.save()
        
        # Log the facility creation
        AuditService.log_audit_event(
            user=request.user,
            action='facility_create',
            severity='medium',
            resource_type='healthcare_facility',
            resource_id=facility.facility_id,
            resource_name=facility.name,
            description=f"Created healthcare facility: {facility.name}",
            request=request
        )
        
        return Response({
            'success': True,
            'data': HealthcareFacilitySerializer(facility).data,
        }, status=status.HTTP_201_CREATED)
    
    @audit_log(action='facility_update', severity='medium')
    def update(self, request, *args, **kwargs):
        """Update healthcare facility"""
        facility = self.get_object()
        serializer = self.get_serializer(facility, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated_facility = serializer.save()
        
        return Response({
            'success': True,
            'data': HealthcareFacilitySerializer(updated_facility).data,
        })
    
    @action(detail=True, methods=['get'])
    @audit_data_access(data_type='facility_info', access_type='view')
    def statistics(self, request, pk=None):
        """Get facility statistics"""
        facility = self.get_object()
        
        stats = {
            'facility_id': facility.facility_id,
            'facility_name': facility.name,
            'total_staff': facility.facility_staff.count(),
            'verified_staff': facility.facility_staff.filter(verification_status='verified').count(),
            'total_patients': facility.primary_patients.count(),
            'total_records': facility.originated_records.count(),
            'shared_records_count': facility.shared_records.count(),
            'access_requests_count': 0,  # TODO: Implement access request tracking
            'last_activity': facility.updated_at
        }
        
        serializer = FacilityStatisticsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    @audit_data_access(data_type='facility_staff', access_type='view')
    def staff(self, request, pk=None):
        """Get all staff for a facility"""
        facility = self.get_object()
        staff = facility.facility_staff.all()
        
        # Filter by role
        role = request.query_params.get('role')
        if role:
            staff = staff.filter(role=role)
        
        # Filter by verification status
        verification_status = request.query_params.get('verification_status')
        if verification_status:
            staff = staff.filter(verification_status=verification_status)
        
        serializer = FacilityStaffSerializer(staff, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    @audit_data_access(data_type='facility_patients', access_type='view')
    def patients(self, request, pk=None):
        """Get patients associated with this facility"""
        facility = self.get_object()
        patients = facility.primary_patients.all() | facility.registered_patients.all()
        serializer = PatientSerializer(patients, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'count': patients.count()
        })

    @action(detail=True, methods=['post'])
    @audit_log(action='facility_approve', severity='high')
    def approve(self, request, pk=None):
        """Approve a healthcare facility"""
        facility = self.get_object()
        
        if facility.registration_status == HealthcareFacility.RegistrationStatus.APPROVED:
            return Response({
                'success': False,
                'error': 'Facility is already approved'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        facility.registration_status = HealthcareFacility.RegistrationStatus.APPROVED
        facility.is_active = True
        facility.approved_at = timezone.now()
        facility.approved_by = request.user
        facility.save()
        
        # Log the approval
        AuditService.log_audit_event(
            user=request.user,
            action='facility_approved',
            resource_type='healthcare_facility',
            resource_id=facility.id,
            resource_name=facility.name,
            description=f'Facility {facility.name} approved by admin {request.user.get_full_name()}',
            ip_address=request.META.get('REMOTE_ADDR', ''),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            response_status=200
        )
        
        serializer = self.get_serializer(facility)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': f'Facility {facility.name} approved successfully'
        })

    @action(detail=True, methods=['post'])
    @audit_log(action='facility_reject', severity='high')
    def reject(self, request, pk=None):
        """Reject a healthcare facility"""
        facility = self.get_object()
        reason = request.data.get('reason', 'No reason provided')
        
        if facility.registration_status == HealthcareFacility.RegistrationStatus.REJECTED:
            return Response({
                'success': False,
                'error': 'Facility is already rejected'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        facility.registration_status = HealthcareFacility.RegistrationStatus.REJECTED
        facility.is_active = False
        facility.rejected_at = timezone.now()
        facility.rejected_by = request.user
        facility.rejection_reason = reason
        facility.save()
        
        # Log the rejection
        AuditService.log_audit_event(
            user=request.user,
            action='facility_rejected',
            resource_type='healthcare_facility',
            resource_id=facility.id,
            resource_name=facility.name,
            description=f'Facility {facility.name} rejected by admin {request.user.get_full_name()}. Reason: {reason}',
            ip_address=request.META.get('REMOTE_ADDR', ''),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            response_status=200
        )
        
        serializer = self.get_serializer(facility)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': f'Facility {facility.name} rejected successfully'
        })

    @action(detail=False, methods=['get'])
    @audit_log(action='facilities_export', severity='low')
    def export(self, request):
        """Export healthcare facilities data"""
        try:
            import csv
            from django.http import HttpResponse
            
            # Get query parameters for filtering
            facility_type = request.GET.get('facility_type')
            status_filter = request.GET.get('status')
            region = request.GET.get('region')
            city = request.GET.get('city')
            search = request.GET.get('search')
            
            # Start with all facilities
            queryset = HealthcareFacility.objects.all()
            
            # Apply filters
            if facility_type:
                queryset = queryset.filter(facility_type=facility_type)
            
            if status_filter:
                queryset = queryset.filter(registration_status=status_filter)
            
            if region:
                queryset = queryset.filter(region__icontains=region)
            
            if city:
                queryset = queryset.filter(city__icontains=city)
            
            if search:
                queryset = queryset.filter(
                    Q(name__icontains=search) | Q(facility_id__icontains=search)
                )
            
            # Order by name
            queryset = queryset.order_by('name')
            
            # Create CSV response
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename="facilities_export_{timezone.now().strftime("%Y%m%d_%H%M%S")}.csv"'
            
            # Create CSV writer
            writer = csv.writer(response)
            
            # Write header
            writer.writerow([
                'ID', 'Name', 'Facility ID', 'Type', 'License Number', 'Region', 'City',
                'Address', 'Phone', 'Email', 'Registration Status', 'Is Active',
                'Staff Count', 'Patient Count', 'Created At', 'Approved At'
            ])
            
            # Write data
            for facility in queryset:
                writer.writerow([
                    facility.id,
                    facility.name,
                    facility.facility_id,
                    facility.facility_type,
                    facility.license_number,
                    facility.region,
                    facility.city,
                    facility.address,
                    facility.phone_number,
                    facility.email,
                    facility.registration_status,
                    'Yes' if facility.is_active else 'No',
                    facility.get_staff_count(),
                    facility.get_patient_count(),
                    facility.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    facility.approved_at.strftime('%Y-%m-%d %H:%M:%S') if facility.approved_at else ''
                ])
            
            # Log the export
            AuditService.log_audit_event(
                user=request.user,
                action='facilities_exported',
                resource_type='healthcare_facility',
                resource_id=None,
                resource_name='Facilities Export',
                description=f'Exported {queryset.count()} facilities by admin {request.user.get_full_name()}',
                ip_address=request.META.get('REMOTE_ADDR', ''),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                response_status=200
            )
            
            return response
            
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Facility Staff Views
class FacilityStaffViewSet(viewsets.ModelViewSet):
    """API endpoint for facility staff management"""
    queryset = FacilityStaff.objects.all()
    serializer_class = FacilityStaffSerializer
    pagination_class = PageNumberPagination
    
    def get_serializer_class(self):
        if self.action == 'create':
            return FacilityStaffCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return FacilityStaffUpdateSerializer
        elif self.action == 'verify':
            return StaffVerificationSerializer
        elif self.action == 'create_staff_member':
            return CreateStaffMemberSerializer
        elif self.action == 'assign_role':
            return AssignRoleSerializer
        elif self.action == 'grant_permission':
            return GrantPermissionSerializer
        elif self.action == 'create_verification_request':
            return FacilityRoleVerificationRequestSerializer
        elif self.action == 'approve_staff':
            return FacilityStaffApprovalSerializer
        return FacilityStaffSerializer
    
    @audit_log(action='staff_list', severity='low')
    def list(self, request, *args, **kwargs):
        """List facility staff with filtering"""
        queryset = self.get_queryset()
        
        # Filter by facility
        facility_id = request.query_params.get('facility')
        if facility_id:
            queryset = queryset.filter(facility_id=facility_id)
        
        # Filter by role
        role = request.query_params.get('role')
        if role:
            queryset = queryset.filter(role=role)
        
        # Filter by verification status
        verification_status = request.query_params.get('verification_status')
        if verification_status:
            queryset = queryset.filter(verification_status=verification_status)
        
        # Filter by active status
        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        # Search by name or staff_id
        search = request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(user__first_name__icontains=search) |
                Q(user__last_name__icontains=search) |
                Q(staff_id__icontains=search)
            )
        
        # Order by
        ordering = request.query_params.get('ordering', 'facility__name')
        queryset = queryset.order_by(ordering)
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @audit_log(action='staff_create', severity='medium')
    def create(self, request, *args, **kwargs):
        """Create a new facility staff member"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Set the assigned_by field
        validated_data = serializer.validated_data
        validated_data['assigned_by'] = request.user
        
        staff = FacilityStaff.objects.create(**validated_data)
        
        # Log the staff creation
        AuditService.log_audit_event(
            user=request.user,
            action='staff_create',
            severity='medium',
            resource_type='facility_staff',
            resource_id=staff.staff_id,
            resource_name=f"{staff.user.get_full_name()} at {staff.facility.name}",
            description=f"Assigned {staff.user.get_full_name()} as {staff.get_role_display()} to {staff.facility.name}",
            request=request
        )
        
        return Response(
            FacilityStaffSerializer(staff).data,
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=True, methods=['post'])
    @audit_log(action='staff_verify', severity='high')
    def verify(self, request, pk=None):
        """Verify a staff member"""
        staff = self.get_object()
        serializer = self.get_serializer(staff, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        
        # Set verification details
        validated_data = serializer.validated_data
        validated_data['verified_by'] = request.user
        validated_data['verification_date'] = timezone.now()
        
        staff = serializer.save(**validated_data)
        
        return Response(FacilityStaffSerializer(staff).data)
    
    @action(detail=True, methods=['get'])
    @audit_data_access(data_type='staff_permissions', access_type='view')
    def permissions(self, request, pk=None):
        """Get staff member permissions"""
        staff = self.get_object()
        permissions = staff.get_facility_permissions()
        
        return Response({
            'staff_id': staff.staff_id,
            'staff_name': staff.user.get_full_name(),
            'facility': staff.facility.name,
            'role': staff.get_role_display(),
            'permissions': permissions,
            'can_perform_actions': {
                'create_records': staff.can_perform_action('create_records'),
                'access_shared_records': staff.can_perform_action('access_shared_records'),
                'prescribe_medications': staff.can_perform_action('prescribe_medications'),
                'verify_staff': staff.can_perform_action('verify_staff'),
                'manage_facility': staff.can_perform_action('manage_facility'),
            }
        })
    
    @action(detail=False, methods=['post'])
    @audit_log(action='staff_member_create', severity='high')
    def create_staff_member(self, request):
        """Create a complete staff member (User + UserRole + FacilityStaff)"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        
        # Create User
        user_data = {
            'username': data['username'],
            'email': data['email'],
            'first_name': data['first_name'],
            'last_name': data['last_name'],
            'phone_number': data.get('phone_number', ''),
            'date_of_birth': data.get('date_of_birth'),
            'address': data.get('address', ''),
        }
        
        # Generate a temporary password (user will change it on first login)
        import secrets
        import string
        temp_password = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(12))
        user_data['password'] = temp_password
        
        user = User.objects.create_user(**user_data)
        
        # Create UserRole
        from users.models import UserRole
        user_role = UserRole.objects.create(
            user=user,
            role=data['role'],
            is_primary=data.get('is_primary_facility', True),
            assigned_by=request.user,
            assigned_reason=data.get('assignment_reason', 'Created by facility admin'),
            is_verified=True,  # Auto-verify since admin is creating
            verified_by=request.user,
            verified_date=timezone.now(),
            verification_notes='Auto-verified by facility admin'
        )
        
        # Create FacilityStaff
        facility_staff_data = {
            'user': user,
            'facility': data['facility'],
            'staff_id': data['staff_id'],
            'role': data['role'],
            'is_primary_facility': data.get('is_primary_facility', True),
            'license_number': data.get('license_number', ''),
            'specialization': data.get('specialization', ''),
            'qualifications': data.get('qualifications', []),
            'can_create_records': data.get('can_create_records', True),
            'can_access_shared_records': data.get('can_access_shared_records', True),
            'can_verify_other_staff': data.get('can_verify_other_staff', False),
            'can_manage_facility': data.get('can_manage_facility', False),
            'assigned_by': request.user,
            'assignment_reason': data.get('assignment_reason', ''),
            'verification_status': 'verified',
            'verified_by': request.user,
            'verification_date': timezone.now(),
            'verification_notes': 'Auto-verified by facility admin'
        }
        
        staff = FacilityStaff.objects.create(**facility_staff_data)
        
        # Log the complete staff creation
        AuditService.log_audit_event(
            user=request.user,
            action='staff_member_create',
            severity='high',
            resource_type='facility_staff',
            resource_id=staff.staff_id,
            resource_name=f"{user.get_full_name()} at {staff.facility.name}",
            description=f"Created complete staff member: {user.get_full_name()} as {staff.get_role_display()} at {staff.facility.name}",
            request=request
        )
        
        return Response({
            'message': 'Staff member created successfully',
            'staff_member': FacilityStaffSerializer(staff).data,
            'temporary_password': temp_password,
            'user_id': user.id,
            'username': user.username
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'])
    @audit_log(action='role_assignment', severity='medium')
    def assign_role(self, request, pk=None):
        """Assign a role to an existing user"""
        staff = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        
        # Create UserRole
        from users.models import UserRole
        user_role = UserRole.objects.create(
            user=staff.user,
            role=data['role'],
            is_primary=data.get('is_primary', False),
            assigned_by=request.user,
            assigned_reason=data.get('assigned_reason', ''),
            is_verified=True,
            verified_by=request.user,
            verified_date=timezone.now(),
            verification_notes='Role assigned by facility admin'
        )
        
        # Log the role assignment
        AuditService.log_audit_event(
            user=request.user,
            action='role_assignment',
            severity='medium',
            resource_type='user_role',
            resource_id=user_role.id,
            resource_name=f"{staff.user.get_full_name()} - {user_role.get_role_display()}",
            description=f"Assigned {user_role.get_role_display()} role to {staff.user.get_full_name()}",
            request=request
        )
        
        return Response({
            'message': 'Role assigned successfully',
            'user_role': {
                'id': user_role.id,
                'role': user_role.role,
                'role_display': user_role.get_role_display(),
                'is_primary': user_role.is_primary,
                'assigned_date': user_role.assigned_date,
                'is_verified': user_role.is_verified
            }
        })
    
    @action(detail=True, methods=['post'])
    @audit_log(action='permission_grant', severity='medium')
    def grant_permission(self, request, pk=None):
        """Grant a permission to a user"""
        staff = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        
        # Get the permission
        from users.models import Permission, UserPermission
        try:
            permission = Permission.objects.get(code=data['permission_code'])
        except Permission.DoesNotExist:
            return Response(
                {'error': 'Permission not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Create UserPermission
        user_permission = UserPermission.objects.create(
            user=staff.user,
            permission=permission,
            is_active=True,
            is_granted=data.get('is_granted', True),
            assigned_by=request.user,
            assigned_reason=data.get('assigned_reason', ''),
            expiry_date=data.get('expiry_date')
        )
        
        # Log the permission grant
        AuditService.log_audit_event(
            user=request.user,
            action='permission_grant',
            severity='medium',
            resource_type='user_permission',
            resource_id=user_permission.id,
            resource_name=f"{staff.user.get_full_name()} - {permission.name}",
            description=f"Granted {permission.name} permission to {staff.user.get_full_name()}",
            request=request
        )
        
        return Response({
            'message': 'Permission granted successfully',
            'user_permission': {
                'id': user_permission.id,
                'permission_code': permission.code,
                'permission_name': permission.name,
                'is_granted': user_permission.is_granted,
                'assigned_date': user_permission.assigned_date,
                'expiry_date': user_permission.expiry_date
            }
        })
    
    @action(detail=False, methods=['post'])
    @audit_log(action='verification_request_create', severity='medium')
    def create_verification_request(self, request):
        """Create a role verification request for a user"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        
        # Create RoleVerificationRequest
        from users.models import RoleVerificationRequest
        verification_request = RoleVerificationRequest.objects.create(
            user=data['user'],
            requested_role=data['requested_role'],
            reason=data['reason'],
            additional_info=data.get('additional_info', {})
        )
        
        # Log the verification request
        AuditService.log_audit_event(
            user=request.user,
            action='verification_request_create',
            severity='medium',
            resource_type='role_verification_request',
            resource_id=verification_request.id,
            resource_name=f"{data['user'].get_full_name()} - {verification_request.get_requested_role_display()}",
            description=f"Created verification request for {data['user'].get_full_name()} for {verification_request.get_requested_role_display()} role",
            request=request
        )
        
        return Response({
            'message': 'Verification request created successfully',
            'verification_request': {
                'id': verification_request.id,
                'user': data['user'].get_full_name(),
                'requested_role': verification_request.get_requested_role_display(),
                'status': verification_request.get_status_display(),
                'created_at': verification_request.created_at
            }
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'])
    @audit_log(action='staff_approval', severity='high')
    def approve_staff(self, request, pk=None):
        """Approve or reject a staff member"""
        staff = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        action = data['action']
        
        if action == 'approve':
            # Approve the staff member
            staff.verification_status = 'verified'
            staff.verified_by = request.user
            staff.verification_date = timezone.now()
            staff.verification_notes = data.get('verification_notes', 'Approved by facility admin')
            staff.save()
            
            # Also approve their UserRole if it exists
            from users.models import UserRole
            user_role = UserRole.objects.filter(
                user=staff.user, 
                role=staff.role, 
                is_active=True
            ).first()
            
            if user_role:
                user_role.is_verified = True
                user_role.verified_by = request.user
                user_role.verified_date = timezone.now()
                user_role.verification_notes = 'Approved by facility admin'
                user_role.save()
            
            message = 'Staff member approved successfully'
            audit_action = 'staff_approve'
            
        else:  # reject
            # Reject the staff member
            staff.verification_status = 'rejected'
            staff.verified_by = request.user
            staff.verification_date = timezone.now()
            staff.verification_notes = f"Rejected: {data.get('rejection_reason', 'No reason provided')}"
            staff.save()
            
            message = 'Staff member rejected'
            audit_action = 'staff_reject'
        
        # Log the approval/rejection
        AuditService.log_audit_event(
            user=request.user,
            action=audit_action,
            severity='high',
            resource_type='facility_staff',
            resource_id=staff.staff_id,
            resource_name=f"{staff.user.get_full_name()} at {staff.facility.name}",
            description=f"{action.title()}d {staff.user.get_full_name()} as {staff.get_role_display()} at {staff.facility.name}",
            request=request
        )
        
        return Response({
            'message': message,
            'staff_member': FacilityStaffSerializer(staff).data
        })
    
    @action(detail=False, methods=['get'])
    @audit_data_access(data_type='pending_approvals', access_type='view')
    def pending_approvals(self, request):
        """Get list of staff members pending approval"""
        # Get staff members pending verification
        pending_staff = FacilityStaff.objects.filter(
            verification_status='pending',
            facility__in=request.user.facility_affiliations.values_list('facility', flat=True)
        )
        
        # Get pending role verification requests
        from users.models import RoleVerificationRequest
        pending_requests = RoleVerificationRequest.objects.filter(
            status='pending',
            user__facility_affiliations__facility__in=request.user.facility_affiliations.values_list('facility', flat=True)
        )
        
        return Response({
            'pending_staff': FacilityStaffSerializer(pending_staff, many=True).data,
            'pending_requests': [{
                'id': req.id,
                'user': req.user.get_full_name(),
                'requested_role': req.get_requested_role_display(),
                'reason': req.reason,
                'created_at': req.created_at
            } for req in pending_requests],
            'total_pending': pending_staff.count() + pending_requests.count()
        })

# Facility Role Verification Views
class FacilityRoleVerificationViewSet(viewsets.ViewSet):
    """API endpoint for facility-specific role verification management"""
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter verification requests by user's facility"""
        from users.models import RoleVerificationRequest
        
        # If user is system admin, show all requests
        if self.request.user.has_role('admin'):
            return RoleVerificationRequest.objects.all()
        
        # Otherwise, show only requests for users in the same facility
        user_facilities = self.request.user.facility_affiliations.values_list('facility', flat=True)
        return RoleVerificationRequest.objects.filter(
            user__facility_affiliations__facility__in=user_facilities
        )
    
    @action(detail=False, methods=['get'])
    @audit_data_access(data_type='verification_requests', access_type='view')
    def list_requests(self, request):
        """List role verification requests for the facility"""
        queryset = self.get_queryset()
        
        # Filter by status
        status_filter = request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by role
        role_filter = request.query_params.get('role')
        if role_filter:
            queryset = queryset.filter(requested_role=role_filter)
        
        # Search by user name
        search = request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(user__first_name__icontains=search) |
                Q(user__last_name__icontains=search) |
                Q(user__email__icontains=search)
            )
        
        # Order by creation date
        queryset = queryset.order_by('-created_at')
        
        # Paginate
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(queryset, request)
        
        return paginator.get_paginated_response([{
            'id': req.id,
            'user': req.user.get_full_name(),
            'user_email': req.user.email,
            'requested_role': req.get_requested_role_display(),
            'request_type': req.get_request_type_display(),
            'status': req.get_status_display(),
            'reason': req.reason,
            'created_at': req.created_at,
            'reviewed_by': req.reviewed_by.get_full_name() if req.reviewed_by else None,
            'review_date': req.review_date
        } for req in page])
    
    @action(detail=True, methods=['post'])
    @audit_log(action='verification_approve', severity='high')
    def approve_request(self, request, pk=None):
        """Approve a role verification request"""
        from users.models import RoleVerificationRequest, UserRole
        
        try:
            verification_request = self.get_queryset().get(id=pk)
        except RoleVerificationRequest.DoesNotExist:
            return Response(
                {'error': 'Verification request not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Update the request status
        verification_request.status = 'approved'
        verification_request.reviewed_by = request.user
        verification_request.review_date = timezone.now()
        verification_request.admin_notes = request.data.get('admin_notes', 'Approved by facility admin')
        verification_request.save()
        
        # Create or update UserRole
        user_role, created = UserRole.objects.get_or_create(
            user=verification_request.user,
            role=verification_request.requested_role,
            defaults={
                'is_primary': False,
                'assigned_by': request.user,
                'assigned_reason': f'Approved verification request #{verification_request.id}',
                'is_verified': True,
                'verified_by': request.user,
                'verified_date': timezone.now(),
                'verification_notes': 'Approved by facility admin'
            }
        )
        
        if not created:
            # Update existing role
            user_role.is_verified = True
            user_role.verified_by = request.user
            user_role.verified_date = timezone.now()
            user_role.verification_notes = 'Approved by facility admin'
            user_role.save()
        
        # Log the approval
        AuditService.log_audit_event(
            user=request.user,
            action='verification_approve',
            severity='high',
            resource_type='role_verification_request',
            resource_id=verification_request.id,
            resource_name=f"{verification_request.user.get_full_name()} - {verification_request.get_requested_role_display()}",
            description=f"Approved {verification_request.get_requested_role_display()} role for {verification_request.user.get_full_name()}",
            request=request
        )
        
        return Response({
            'message': 'Verification request approved successfully',
            'verification_request': {
                'id': verification_request.id,
                'user': verification_request.user.get_full_name(),
                'requested_role': verification_request.get_requested_role_display(),
                'status': verification_request.get_status_display(),
                'approved_by': request.user.get_full_name(),
                'approved_at': verification_request.review_date
            }
        })
    
    @action(detail=True, methods=['post'])
    @audit_log(action='verification_reject', severity='high')
    def reject_request(self, request, pk=None):
        """Reject a role verification request"""
        from users.models import RoleVerificationRequest
        
        try:
            verification_request = self.get_queryset().get(id=pk)
        except RoleVerificationRequest.DoesNotExist:
            return Response(
                {'error': 'Verification request not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        rejection_reason = request.data.get('rejection_reason')
        if not rejection_reason:
            return Response(
                {'error': 'Rejection reason is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update the request status
        verification_request.status = 'rejected'
        verification_request.reviewed_by = request.user
        verification_request.review_date = timezone.now()
        verification_request.rejection_reason = rejection_reason
        verification_request.admin_notes = request.data.get('admin_notes', 'Rejected by facility admin')
        verification_request.save()
        
        # Log the rejection
        AuditService.log_audit_event(
            user=request.user,
            action='verification_reject',
            severity='high',
            resource_type='role_verification_request',
            resource_id=verification_request.id,
            resource_name=f"{verification_request.user.get_full_name()} - {verification_request.get_requested_role_display()}",
            description=f"Rejected {verification_request.get_requested_role_display()} role for {verification_request.user.get_full_name()}: {rejection_reason}",
            request=request
        )
        
        return Response({
            'message': 'Verification request rejected successfully',
            'verification_request': {
                'id': verification_request.id,
                'user': verification_request.user.get_full_name(),
                'requested_role': verification_request.get_requested_role_display(),
                'status': verification_request.get_status_display(),
                'rejected_by': request.user.get_full_name(),
                'rejected_at': verification_request.review_date,
                'rejection_reason': rejection_reason
            }
        })

# Cross-Facility Access Views
class CrossFacilityAccessViewSet(viewsets.ViewSet):
    """API endpoint for cross-facility record access"""
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['post'])
    @audit_log(action='cross_facility_access_request', severity='medium')
    def request_access(self, request):
        """Request access to patient records from another facility"""
        serializer = CrossFacilityAccessRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        requesting_facility = data['requesting_facility']
        patient_id = data['patient_id']
        emergency_access = data.get('emergency_access', False)
        
        # Get the patient
        try:
            patient = Patient.objects.get(user__fayda_id=patient_id)
        except Patient.DoesNotExist:
            return Response(
                {'error': 'Patient not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check if requesting facility has access to this patient's records
        accessible_records = []
        consent_required = False
        emergency_override = False
        
        # Get records that can be shared
        records = MedicalRecord.objects.filter(patient=patient)
        
        for record in records:
            # Check sharing level and consent
            if record.sharing_level == 'private':
                # Only originating facility can access
                if record.originating_facility == requesting_facility:
                    accessible_records.append(record)
            
            elif record.sharing_level == 'consent_required':
                # Need patient consent
                if record.consent_for_sharing:
                    accessible_records.append(record)
                else:
                    consent_required = True
            
            elif record.sharing_level == 'emergency_only':
                # Only accessible in emergencies
                if emergency_access:
                    accessible_records.append(record)
                    emergency_override = True
                elif record.consent_for_sharing:
                    accessible_records.append(record)
            
            elif record.sharing_level == 'full_share':
                # Available to all authorized facilities
                if record.consent_for_sharing:
                    accessible_records.append(record)
        
        # Log the access request
        AuditService.log_data_access(
            user=request.user,
            access_type='request',
            data_type='cross_facility_records',
            patient_id=patient_id,
            patient_name=patient.user.get_full_name(),
            resource_id=str(requesting_facility.id),
            resource_summary=f"Cross-facility access request from {requesting_facility.name}",
            purpose=data.get('access_purpose', 'treatment'),
            request=request
        )
        
        response_data = {
            'access_granted': len(accessible_records) > 0,
            'records_available': MedicalRecordSerializer(accessible_records, many=True).data,
            'access_reason': 'Emergency access granted' if emergency_override else 'Normal access',
            'consent_required': consent_required,
            'emergency_override': emergency_override,
            'total_records_found': records.count(),
            'accessible_records_count': len(accessible_records)
        }
        
        return Response(response_data)
    
    @action(detail=False, methods=['get'])
    @audit_data_access(data_type='shared_records', access_type='view')
    def shared_records(self, request):
        """Get records shared with the requesting facility"""
        facility_id = request.query_params.get('facility_id')
        if not facility_id:
            return Response(
                {'error': 'facility_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            facility = HealthcareFacility.objects.get(facility_id=facility_id)
        except HealthcareFacility.DoesNotExist:
            return Response(
                {'error': 'Facility not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get records shared with this facility
        shared_records = facility.shared_records.all()
        
        # Filter by patient if provided
        patient_id = request.query_params.get('patient_id')
        if patient_id:
            shared_records = shared_records.filter(patient__user__fayda_id=patient_id)
        
        serializer = MedicalRecordSerializer(shared_records, many=True)
        return Response(serializer.data)

# Enhanced Medical Record Views with Cross-Facility Support
class MedicalRecordViewSet(viewsets.ModelViewSet):
    """Enhanced medical record viewset with cross-facility support"""
    queryset = MedicalRecord.objects.all()
    serializer_class = MedicalRecordSerializer
    pagination_class = PageNumberPagination
    
    def get_serializer_class(self):
        if self.action == 'create':
            return MedicalRecordCreateSerializer
        return MedicalRecordSerializer
    
    def get_queryset(self):
        """Get medical records with OTP validation for providers"""
        user = self.request.user
        otp = self.request.query_params.get('otp')
        
        # Patients can access their own records
        if user.has_role('patient'):
            return MedicalRecord.objects.filter(patient__user=user)
        
        # Providers need OTP validation
        if not otp:
            return MedicalRecord.objects.none()
        
        try:
            import hashlib
            from users.models import RecordAccessRequest
            
            otp_hash = hashlib.sha256(str(otp).encode()).hexdigest()
            access_request = RecordAccessRequest.objects.get(
                provider=user,
                otp_hash=otp_hash,
                is_used=False,
                expires_at__gte=timezone.now()
            )
            
            # Mark as used
            access_request.is_used = True
            access_request.save()
            
            return MedicalRecord.objects.filter(patient=access_request.patient)
            
        except RecordAccessRequest.DoesNotExist:
            return MedicalRecord.objects.none()
    
    def list(self, request, *args, **kwargs):
        """List medical records with facility filtering"""
        user = self.request.user
        otp = self.request.query_params.get('otp')

        # Patients can access their own records without OTP
        if user.has_role('patient'):
            queryset = MedicalRecord.objects.filter(patient__user=user)
        # Providers need OTP validation
        elif user.has_role('doctor') or user.has_role('nurse'):
            if not otp:
                return Response({'success': False, 'error': 'OTP is required to access medical records.'}, status=status.HTTP_400_BAD_REQUEST)
            try:
                import hashlib
                from users.models import RecordAccessRequest

                otp_hash = hashlib.sha256(str(otp).encode()).hexdigest()
                access_request = RecordAccessRequest.objects.get(
                    provider=user,
                    otp_hash=otp_hash,
                    is_used=False,
                    expires_at__gte=timezone.now()
                )

                # Mark as used
                access_request.is_used = True
                access_request.save()

                queryset = MedicalRecord.objects.filter(patient=access_request.patient)

            except RecordAccessRequest.DoesNotExist:
                return Response({'success': False, 'error': 'Invalid or expired OTP, or access request not found.'}, status=status.HTTP_400_BAD_REQUEST)
            except Exception as e:
                return Response({'success': False, 'error': f"An error occurred during OTP validation: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            return Response({'success': False, 'error': 'Unauthorized to access medical records.'}, status=status.HTTP_403_FORBIDDEN)

        # Filter by originating facility
        facility_id = request.query_params.get('facility_id')
        if facility_id:
            queryset = queryset.filter(originating_facility__facility_id=facility_id)

        # Filter by sharing level
        sharing_level = request.query_params.get('sharing_level')
        if sharing_level:
            queryset = queryset.filter(sharing_level=sharing_level)

        # Filter by patient
        patient_id = request.query_params.get('patient_id')
        if patient_id:
            queryset = queryset.filter(patient__user__fayda_id=patient_id)

        # Filter by record type
        record_type = request.query_params.get('record_type')
        if record_type:
            queryset = queryset.filter(record_type=record_type)

        # Search
        search = request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(description__icontains=search)
            )

        # Order by
        ordering = request.query_params.get('ordering', '-visit_date')
        queryset = queryset.order_by(ordering)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @audit_log(action='medical_record_create', severity='medium')
    def create(self, request, *args, **kwargs):
        """Create a new medical record with facility context"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Set the originating facility and created_by_staff if not provided
        validated_data = serializer.validated_data
        if not validated_data.get('originating_facility'):
            # Get the user's primary facility
            user_staff = FacilityStaff.objects.filter(
                user=request.user, 
                is_active=True
            ).first()
            if user_staff:
                validated_data['originating_facility'] = user_staff.facility
                validated_data['created_by_staff'] = user_staff
        
        # Explicitly set provider_name and provider_id from the current user
        validated_data['provider_name'] = request.user.get_full_name()
        validated_data['provider_id'] = request.user.emed_id if request.user.emed_id else str(request.user.id)

        record = MedicalRecord.objects.create(**validated_data)
        
        # Log the record creation
        AuditService.log_audit_event(
            user=request.user,
            action='medical_record_create',
            severity='medium',
            resource_type='medical_record',
            resource_id=str(record.id),
            resource_name=record.title,
            description=f"Created medical record: {record.title}",
            request=request
        )
        
        return Response(
            MedicalRecordSerializer(record).data,
            status=status.HTTP_201_CREATED
        )

# Keep existing views for other models
class PatientViewSet(viewsets.ModelViewSet):
    """ViewSet for patient management"""
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = PageNumberPagination
    
    def get_queryset(self):
        user = self.request.user
        if user.has_role('patient'):
            return Patient.objects.filter(user=user)
        elif user.has_role('doctor') or user.has_role('nurse') or user.has_role('admin'):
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

    @action(detail=False, methods=['get'])
    def my_dashboard(self, request):
        """Get current patient's dashboard data"""
        try:
            # Get the current user's patient record
            patient = Patient.objects.get(user=request.user)
            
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
            
            # Use the PatientDashboardSerializer to ensure proper serialization
            serializer = PatientDashboardSerializer(data=dashboard_data)
            if serializer.is_valid():
                return Response(serializer.data)
            else:
                return Response({'error': 'Invalid dashboard data'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        except Patient.DoesNotExist:
            return Response({'error': 'Patient record not found'}, status=status.HTTP_404_NOT_FOUND)

# Remove duplicate MedicalRecordViewSet - using the enhanced one above
    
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
        if user.has_role('patient'):
            return HealthMetric.objects.filter(patient__user=user)
        elif user.has_role('doctor') or user.has_role('nurse') or user.has_role('admin'):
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
        if user.has_role('patient'):
            return Appointment.objects.filter(patient__user=user)
        elif user.has_role('doctor') or user.has_role('nurse') or user.has_role('admin'):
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
        if user.has_role('patient'):
            return Prescription.objects.filter(patient__user=user)
        elif user.has_role('doctor') or user.has_role('nurse') or user.has_role('admin') or user.has_role('pharmacist'):
            return Prescription.objects.all()
        return Prescription.objects.none()
    
    @action(detail=False, methods=['get'], url_path='dispense-history')
    def dispense_history(self, request):
        """Return prescription dispense events visible to the current user."""
        user = request.user
        dispenses = PrescriptionDispense.objects.select_related(
            'prescription', 'prescription__patient', 'prescription__patient__user', 'facility', 'dispensed_by'
        )

        if user.has_role('patient'):
            dispenses = dispenses.filter(prescription__patient__user=user)
        elif user.has_role('admin') or user.has_role('pharmacist'):
            patient_id = request.query_params.get('patient_id')
            if patient_id:
                dispenses = dispenses.filter(prescription__patient_id=patient_id)
        else:
            return Response({
                'success': False,
                'error': 'Only patients, pharmacists, and administrators can view dispense history.',
            }, status=status.HTTP_403_FORBIDDEN)

        dispenses = dispenses.order_by('-dispensed_at', '-id')
        serializer = PrescriptionDispenseHistorySerializer(dispenses, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'count': dispenses.count(),
        })

    @action(detail=False, methods=['get'], url_path='dispense-summary')
    def dispense_summary(self, request):
        """Return aggregate prescription dispense metrics for pharmacy users."""
        user = request.user
        if not user.has_role('pharmacist') and not user.has_role('admin'):
            return Response({
                'success': False,
                'error': 'Only pharmacists and administrators can view dispense summaries.',
            }, status=status.HTTP_403_FORBIDDEN)

        facility = None
        patient = None
        facility_id = request.query_params.get('facility_id')
        patient_id = request.query_params.get('patient_id')

        if facility_id:
            try:
                facility = HealthcareFacility.objects.get(id=facility_id)
            except HealthcareFacility.DoesNotExist:
                return Response({'facility_id': ['Invalid facility id.']}, status=status.HTTP_400_BAD_REQUEST)

        if patient_id:
            try:
                patient = Patient.objects.get(id=patient_id)
            except Patient.DoesNotExist:
                return Response({'patient_id': ['Invalid patient id.']}, status=status.HTTP_400_BAD_REQUEST)

        summary = PrescriptionDispenseService.get_dispense_summary(facility=facility, patient=patient)
        return Response({
            'success': True,
            'data': summary,
        })

    @action(detail=True, methods=['post'])
    def dispense(self, request, pk=None):
        """Dispense an active prescription from a pharmacy facility."""
        user = request.user
        if not user.has_role('pharmacist') and not user.has_role('admin'):
            return Response({
                'success': False,
                'error': 'Only pharmacists and administrators can dispense prescriptions.',
            }, status=status.HTTP_403_FORBIDDEN)

        prescription = self.get_object()
        serializer = PrescriptionDispenseRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            result = PrescriptionDispenseService.dispense_prescription(
                prescription,
                facility=serializer.validated_data['facility'],
                quantity_dispensed=serializer.validated_data['quantity_dispensed'],
                dispensed_by_name=serializer.validated_data['dispensed_by_name'],
                batch_number=serializer.validated_data['batch_number'],
                notes=serializer.validated_data.get('notes', ''),
                actor=user,
            )
        except PrescriptionDispenseService.DuplicateDispenseError as exc:
            return Response({
                'success': False,
                'error': str(exc),
            }, status=status.HTTP_409_CONFLICT)
        except DjangoValidationError as exc:
            message = exc.messages[0] if hasattr(exc, 'messages') else str(exc)
            return Response({
                'success': False,
                'error': message,
            }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            'success': True,
            'data': {
                'prescription': {
                    'id': str(result['prescription'].id),
                    'status': result['prescription'].status,
                    'refills_remaining': result['refills_remaining'],
                    'dispense_count': result['dispense_count'],
                    'last_dispensed_at': result['dispense'].dispensed_at.isoformat(),
                },
                'dispense': PrescriptionDispenseSerializer(result['dispense']).data,
            },
        }, status=status.HTTP_201_CREATED)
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
            ip_address=self.request.META.get('REMOTE_ADDR'),
            user_agent=self.request.META.get('HTTP_USER_AGENT', '')
        )
        
        return Response({'message': 'Refill request submitted successfully'})

class EmergencyContactViewSet(viewsets.ModelViewSet):
    """ViewSet for emergency contacts"""
    serializer_class = EmergencyContactSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.has_role('patient'):
            return EmergencyContact.objects.filter(patient__user=user)
        elif user.has_role('doctor') or user.has_role('nurse') or user.has_role('admin'):
            return EmergencyContact.objects.all()
        return EmergencyContact.objects.none()

    def perform_create(self, serializer):
        """Automatically associate emergency contact with current user's patient profile"""
        user = self.request.user
        if user.has_role('patient'):
            try:
                patient = Patient.objects.get(user=user)
                serializer.save(patient=patient)
            except Patient.DoesNotExist:
                raise serializers.ValidationError("Patient profile not found")
        else:
            # For healthcare providers, they need to specify the patient
            if 'patient' not in serializer.validated_data:
                raise serializers.ValidationError("Patient is required for healthcare providers")
            serializer.save()

class EmergencyPlanViewSet(viewsets.ModelViewSet):
    """ViewSet for emergency plans"""
    serializer_class = EmergencyPlanSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.has_role('patient'):
            return EmergencyPlan.objects.filter(patient__user=user)
        elif user.has_role('doctor') or user.has_role('nurse') or user.has_role('admin'):
            return EmergencyPlan.objects.all()
        return EmergencyPlan.objects.none()

    def perform_create(self, serializer):
        """Automatically associate emergency plan with current user's patient profile"""
        user = self.request.user
        if user.has_role('patient'):
            try:
                patient = Patient.objects.get(user=user)
                serializer.save(patient=patient)
            except Patient.DoesNotExist:
                raise serializers.ValidationError("Patient profile not found")
        else:
            # For healthcare providers, they need to specify the patient
            if 'patient' not in serializer.validated_data:
                raise serializers.ValidationError("Patient is required for healthcare providers")
            serializer.save()

    def perform_update(self, serializer):
        """Ensure patient can only update their own emergency plan"""
        user = self.request.user
        if user.has_role('patient'):
            try:
                patient = Patient.objects.get(user=user)
                if serializer.instance.patient != patient:
                    raise serializers.ValidationError("You can only update your own emergency plan.")
                serializer.save()
            except Patient.DoesNotExist:
                raise serializers.ValidationError("Patient profile not found.")
        else:
            # Allow other roles (e.g., admin) to update any emergency plan
            serializer.save()

class SymptomLogViewSet(viewsets.ModelViewSet):
    """ViewSet for symptom logs"""
    serializer_class = SymptomLogSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.has_role('patient'):
            return SymptomLog.objects.filter(patient__user=user)
        elif user.has_role('doctor') or user.has_role('nurse') or user.has_role('admin'):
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
        if request.user.has_role('patient'):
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
    
    if not user.has_role('patient'):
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
        if not user.has_role('doctor') and not user.has_role('nurse') and not user.has_role('admin'):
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

# Audit Views - Moved to users app to avoid conflicts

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
        
        # Log verification - moved to users app
        pass
        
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
    
    # Fix: Use new multi-role system instead of old single role field
    if not user.has_role('doctor') and not user.has_role('nurse'):
        return Response({'error': 'Unauthorized - Requires doctor or nurse role'}, status=403)
    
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
    
    if not user.has_role('doctor') and not user.has_role('nurse') and not user.has_role('admin'):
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
    
    if not user.has_role('doctor') and not user.has_role('nurse'):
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
    
    if not user.has_role('doctor') and not user.has_role('nurse'):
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
    
    if not user.has_role('doctor') and not user.has_role('nurse') and not user.has_role('admin'):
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
    
    if not user.has_role('doctor') and not user.has_role('nurse'):
        return Response({'error': 'Unauthorized'}, status=403)
    
    # Get lab results that need review (mock implementation)
    pending_results = MedicalRecord.objects.filter(
        record_type='lab_result',
        provider_name__icontains=user.get_full_name(),
        created_at__gte=timezone.now() - timedelta(days=7)
    ).order_by('-created_at')
    
    serializer = MedicalRecordSerializer(pending_results, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_patient_details_by_identifier(request, identifier):
    """Get patient details by eMedID or Fayda ID"""
    try:
        patient = Patient.objects.get(Q(user__emed_id=identifier) | Q(user__fayda_id=identifier))
        serializer = PatientSerializer(patient)
        return Response({'success': True, 'data': serializer.data})
    except Patient.DoesNotExist:
        return Response({'success': False, 'error': 'Patient not found'}, status=404)

# Enhanced Visit Record Management
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_visit_record(request):
    """Create new visit record"""
    user = request.user
    
    if not user.has_role('doctor') and not user.has_role('nurse'):
        return Response({'error': 'Unauthorized'}, status=403)
    
    # Get the user's facility
    try:
        staff_profile = FacilityStaff.objects.get(user=user, is_active=True)
        user_facility = staff_profile.facility
    except FacilityStaff.DoesNotExist:
        return Response({'error': 'Provider not associated with an active facility.'}, status=400)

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
        patient = Patient.objects.get(user__fayda_id=patient_id)
        
        # Create visit record
        visit_record = MedicalRecord.objects.create(
            patient=patient,
            record_type='consultation',
            title=f"{visit_type} - {patient.user.get_full_name()}",
            description=chief_complaint,
            provider_name=user.get_full_name(),
            originating_facility=user_facility, # Use the actual facility object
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
        AuditService.log_audit_event(
            user=user,
            action='create',
            resource_type='visit_record',
            resource_id=str(visit_record.id),
            description=f"Created visit record for {patient.user.get_full_name()}",
            severity='medium',
            request=request
        )
        
        return Response(MedicalRecordSerializer(visit_record).data)
        
    except Patient.DoesNotExist:
        return Response({'error': 'Patient not found'}, status=404)
    except Exception as e:
        return Response({'error': f'An unexpected error occurred: {e}'}, status=500)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def provider_visit_records(request):
    """Get visit records for provider"""
    user = request.user
    
    if not user.has_role('doctor') and not user.has_role('nurse'):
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

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def provider_facility_patients(request):
    """Get patients associated with the logged-in provider's facility."""
    user = request.user
    try:
        staff_profile = FacilityStaff.objects.get(user=user, is_active=True)
        facility = staff_profile.facility
    except FacilityStaff.DoesNotExist:
        return Response({"error": "Provider not associated with any active facility."}, status=status.HTTP_400_BAD_REQUEST)

    patients = Patient.objects.filter(Q(registered_facilities=facility) | Q(primary_facility=facility)).distinct()

    serializer = PatientListSerializer(patients, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([AllowAny])  # Allow emergency access without authentication
def validate_fayda_id(request):
    """Validate Fayda ID and check emergency access consent"""
    try:
        data = request.data
        fayda_id = data.get('fayda_id')
        accessor_id = data.get('accessor_id', 'emergency_personnel')
        location = data.get('location', 'Unknown')
        reason = data.get('reason', 'Emergency access')
        
        if not fayda_id:
            return Response({
                'success': False,
                'error': 'Fayda ID is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate Fayda ID
        if not FaydaQRService.validate_fayda_id(fayda_id):
            return Response({
                'success': False,
                'error': 'Invalid or inactive Fayda ID'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Get patient
        patient = FaydaQRService.get_patient_by_fayda_id(fayda_id)
        if not patient:
            return Response({
                'success': False,
                'error': 'Patient not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Check emergency consent
        consent_granted = FaydaQRService.check_emergency_consent(patient)
        
        # Log access attempt
        try:
            from users.models import EmergencyAccessLog
            EmergencyAccessLog.objects.create(
                patient=patient.user,
                accessed_by=None,  # Anonymous emergency access
                emergency_type='fayda_qr_access',
                access_time=timezone.now(),
                location=location,
                reason=reason,
                consent_granted=consent_granted,
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
        except Exception as e:
            # Log error but don't fail the request
            print(f"Failed to log emergency access: {e}")
        
        return Response({
            'success': True,
            'fayda_id': fayda_id,
            'patient_name': patient.user.get_full_name(),
            'consent_granted': consent_granted,
            'message': 'Fayda ID validated successfully'
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])
def emergency_access_by_fayda(request, fayda_id):
    """Get emergency patient info by Fayda ID"""
    try:
        # Validate Fayda ID
        if not FaydaQRService.validate_fayda_id(fayda_id):
            return Response({
                'success': False,
                'error': 'Invalid or inactive Fayda ID'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Get patient
        patient = FaydaQRService.get_patient_by_fayda_id(fayda_id)
        if not patient:
            return Response({
                'success': False,
                'error': 'Patient not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Check emergency consent
        consent_granted = FaydaQRService.check_emergency_consent(patient)
        
        if not consent_granted:
            return Response({
                'success': False,
                'error': 'Emergency access not enabled by patient',
                'consent_granted': False
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Get emergency plan
        try:
            emergency_plan = patient.emergency_plan
        except EmergencyPlan.DoesNotExist:
            emergency_plan = None
        
        # Get emergency contacts
        emergency_contacts = EmergencyContact.objects.filter(patient=patient)
        
        # Prepare emergency data
        emergency_data = {
            'fayda_id': fayda_id,
            'patient_name': patient.user.get_full_name(),
            'blood_type': patient.blood_type or (emergency_plan.blood_type if emergency_plan else None),
            'allergies': patient.allergies or (emergency_plan.allergies if emergency_plan else []),
            'chronic_conditions': patient.chronic_conditions or (emergency_plan.chronic_conditions if emergency_plan else []),
            'current_medications': patient.current_medications or (emergency_plan.current_medications if emergency_plan else []),
            'emergency_contacts': [
                {
                    'name': contact.name,
                    'relationship': contact.relationship,
                    'phone_number': contact.phone_number,
                    'email': contact.email,
                    'is_primary': contact.is_primary
                }
                for contact in emergency_contacts
            ],
            'emergency_instructions': emergency_plan.emergency_instructions if emergency_plan else '',
            'do_not_resuscitate': emergency_plan.do_not_resuscitate if emergency_plan else False,
            'organ_donor': emergency_plan.organ_donor if emergency_plan else False,
            'recent_surgeries': emergency_plan.recent_surgeries if emergency_plan else [],
            'consent_granted': True,
            'access_timestamp': timezone.now().isoformat()
        }
        
        # Log successful access
        try:
            from users.models import EmergencyAccessLog
            EmergencyAccessLog.objects.create(
                patient=patient.user,
                accessed_by=None,
                emergency_type='fayda_qr_access',
                access_time=timezone.now(),
                location=request.META.get('REMOTE_ADDR', 'Unknown'),
                reason='Emergency access via Fayda ID',
                consent_granted=True,
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
        except Exception as e:
            print(f"Failed to log emergency access: {e}")
        
        return Response({
            'success': True,
            'patient_info': emergency_data
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def parse_fayda_qr(request):
    """Parse Fayda ID card QR code"""
    try:
        qr_data = request.data.get('qr_data')
        
        if not qr_data:
            return Response({
                'success': False,
                'error': 'QR data is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Parse QR code
        parsed_data = FaydaQRService.parse_fayda_qr(qr_data)
        
        # Validate Fayda ID
        is_valid = FaydaQRService.validate_fayda_id(parsed_data['fayda_id'])
        
        return Response({
            'success': True,
            'parsed_data': parsed_data,
            'is_valid': is_valid
        })
        
    except ValidationError as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)