from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.pagination import PageNumberPagination
from django.contrib.auth import authenticate
from django.utils import timezone
from django.db.models import Q
from .models import User, UserRole, FaydaVerification, UserSession, RoleVerificationRequest, RoleVerificationDocument, Permission, RolePermission, UserPermission, AuditLog, DataAccessLog, ConsentLog, ComplianceReport, RecordAccessRequest
from .serializers import (UserSerializer, UserRegistrationSerializer, 
                         FaydaVerificationSerializer, LoginSerializer,
                         RoleVerificationRequestSerializer, RoleVerificationDocumentSerializer,
                         RoleVerificationRequestDetailSerializer, RoleRequestSerializer,
                         RoleApprovalSerializer, VerificationRequirementsSerializer)
from .services import FaydaOIDCService, RoleManagementService, RoleVerificationService, PermissionService, AuditService, RegistrationService, PINAuthenticationService, TokenAccessService, EmergencyAccessService, OfflineAccessService, QRCodeService
from .decorators import require_permission, require_role, require_any_role
import random
import hashlib
from django.core.mail import send_mail
from django.template.loader import render_to_string
from datetime import timedelta

class StandardResultsSetPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@require_any_role('doctor', 'nurse', 'admin')
def request_record_access(request):
    """
    Request access to a patient's records by sending an OTP to their email.
    """
    patient_identifier = request.data.get('patient_identifier')
    if not patient_identifier:
        return Response({'error': 'Patient identifier (eMedID or Fayda ID) is required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        patient = User.objects.get(Q(emed_id=patient_identifier) | Q(fayda_id=patient_identifier))
    except User.DoesNotExist:
        return Response({'error': 'Patient not found'}, status=status.HTTP_404_NOT_FOUND)

    provider = request.user

    # Generate OTP
    otp_code = random.randint(100000, 999999)
    otp_hash = hashlib.sha256(str(otp_code).encode()).hexdigest()
    expires_at = timezone.now() + timedelta(minutes=10)

    # Create RecordAccessRequest
    RecordAccessRequest.objects.create(
        provider=provider,
        patient=patient,
        otp_hash=otp_hash,
        expires_at=expires_at
    )

    # Send email
    subject = 'Your eMedID Verification Code'
    html_message = render_to_string('users/otp_email.html', {
        'patient_name': patient.get_full_name(),
        'provider_name': provider.get_full_name(),
        'facility_name': "Addis Ababa General Hospital", # Replace with actual facility name
        'otp_code': otp_code,
    })
    plain_message = f"Your eMedID access code is: {otp_code}"
    from_email = 'no-reply@emedid.com'
    to_email = patient.email

    try:
        send_mail(subject, plain_message, from_email, [to_email], html_message=html_message)
        return Response({'status': 'otp_sent'}, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'error': f'Failed to send email: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def get_users_list(request):
    """Get list of all users with filtering and pagination"""
    try:
        # Get query parameters
        role = request.GET.get('role')
        status_filter = request.GET.get('status')
        search = request.GET.get('search')
        page = request.GET.get('page', 1)
        page_size = request.GET.get('page_size', 20)
        
        # Start with all users
        queryset = User.objects.all()
        
        # Apply filters
        if role:
            queryset = queryset.filter(user_roles__role=role)
        
        if status_filter:
            if status_filter == 'active':
                queryset = queryset.filter(is_active=True)
            elif status_filter == 'inactive':
                queryset = queryset.filter(is_active=False)
        
        if search:
            queryset = queryset.filter(
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(email__icontains=search) |
                Q(fayda_id__icontains=search)
            )
        
        # Order by date joined (newest first)
        queryset = queryset.order_by('-date_joined')
        
        # Simple pagination without DRF pagination
        page = int(page)
        page_size = int(page_size)
        start = (page - 1) * page_size
        end = start + page_size
        
        total_count = queryset.count()
        paginated_queryset = queryset[start:end]
        
        print(f"🔍 DEBUG: paginated_queryset type: {type(paginated_queryset)}")
        print(f"🔍 DEBUG: paginated_queryset count: {len(paginated_queryset)}")
        
        # Serialize the data
        serializer = UserSerializer(paginated_queryset, many=True)
        
        print(f"🔍 DEBUG: serializer.data type: {type(serializer.data)}")
        print(f"🔍 DEBUG: serializer.data length: {len(serializer.data) if isinstance(serializer.data, list) else 'not a list'}")
        
        # Ensure we have a proper array
        users_data = serializer.data if isinstance(serializer.data, list) else []
        
        response_data = {
            'success': True,
            'data': users_data,
            'count': total_count,
            'next': f"?page={page + 1}&page_size={page_size}" if end < total_count else None,
            'previous': f"?page={page - 1}&page_size={page_size}" if page > 1 else None,
        }
        
        print(f"🔍 DEBUG: get_users_list returning {len(users_data)} users")
        print(f"🔍 DEBUG: Response data type: {type(users_data)}")
        print(f"🔍 DEBUG: Response structure: {response_data}")
        
        return Response(response_data)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def get_user_detail(request, user_id):
    """Get detailed information about a specific user"""
    try:
        user = User.objects.get(id=user_id)
        serializer = UserSerializer(user)
        return Response({
            'success': True,
            'data': serializer.data
        })
    except User.DoesNotExist:
        return Response({
            'success': False,
            'error': 'User not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class UserRegistrationView(generics.CreateAPIView):
    """Register new user with Fayda ID"""
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]

class UserProfileView(generics.RetrieveUpdateAPIView):
    """Get and update user profile"""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        return self.request.user

@api_view(['POST'])
@permission_classes([AllowAny])
def fayda_login(request):
    """Login using Fayda ID verification"""
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        fayda_id = serializer.validated_data['fayda_id']
        verification_method = serializer.validated_data['verification_method']
        
        try:
            user = User.objects.get(fayda_id=fayda_id)
            
            # TODO: Integrate with actual Fayda verification API
            # For now, simulate verification
            verification_successful = True
            
            if verification_successful:
                # Create verification record
                FaydaVerification.objects.create(
                    user=user,
                    fayda_id=fayda_id,
                    verification_method=verification_method,
                    verification_status='success',
                    verification_data=serializer.validated_data.get('verification_data', {})
                )
                
                # Generate JWT tokens
                refresh = RefreshToken.for_user(user)
                
                return Response({
                    'access_token': str(refresh.access_token),
                    'refresh_token': str(refresh),
                    'user': UserSerializer(user).data
                })
            else:
                return Response({'error': 'Fayda verification failed'}, 
                              status=status.HTTP_401_UNAUTHORIZED)
                
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, 
                          status=status.HTTP_404_NOT_FOUND)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([AllowAny])
def fayda_authorize(request):
    """Redirect to Fayda authorization"""
    try:
        fayda_service = FaydaOIDCService()
        auth_url, state = fayda_service.get_authorization_url()
        return Response({
            'authorization_url': auth_url,
            'state': state
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def fayda_callback(request):
    """Handle Fayda OIDC callback"""
    code = request.data.get('code')
    state = request.data.get('state')
    
    if not code:
        return Response({'error': 'Authorization code required'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    if not state:
        return Response({'error': 'State parameter required'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    try:
        fayda_service = FaydaOIDCService()
        
        # Complete OIDC authentication
        auth_result = fayda_service.authenticate_user(code, state)
        user_info = auth_result['user_info']
        
        # Extract Fayda ID from user info
        fayda_id = user_info.get('sub') or user_info.get('fayda_id')
        
        if not fayda_id:
            return Response({'error': 'Fayda ID not found in user info'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Use RegistrationService to properly register user with roles
        from users.services import RegistrationService
        registration_service = RegistrationService()
        
        try:
            # Register patient with proper role assignment
            registration_result = registration_service.register_patient(fayda_id)
            user = User.objects.get(fayda_id=fayda_id)
            
            # Update user info with data from Fayda
            user.email = user_info.get('email', user.email)
            user.first_name = user_info.get('given_name', user.first_name)
            user.last_name = user_info.get('family_name', user.last_name)
            user.fayda_verified = True
            user.fayda_verification_date = timezone.now()
            
            # Generate eMedID for new users
            if not user.emed_id:
                from users.services import EMedIDService
                emed_id = EMedIDService.assign_emed_id_to_user(user)
                print(f"✅ Generated eMedID {emed_id} for user {user.fayda_id}")
            
            user.save()
            
            # Create verification record
            FaydaVerification.objects.create(
                user=user,
                fayda_id=fayda_id,
                verification_method='oidc',
                verification_status='success',
                verification_data={
                    'user_info': user_info,
                    'token_response': auth_result['token_response']
                }
            )
            
            # Refresh the user object to ensure latest data (e.g., pin_hash) is loaded
            user.refresh_from_db()

            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh),
                'user': UserSerializer(user).data,
                'user_info': user_info
            })
            
        except Exception as reg_error:
            # If registration fails, create basic user and log the error
            user, created = User.objects.get_or_create(
                fayda_id=fayda_id,
                defaults={
                    'username': f"fayda_{fayda_id}",
                    'email': user_info.get('email', ''),
                    'first_name': user_info.get('given_name', ''),
                    'last_name': user_info.get('family_name', ''),
                    'fayda_verified': True,
                    'fayda_verification_date': timezone.now()
                }
            )
            
            # Update user info if not newly created
            if not created:
                user.email = user_info.get('email', user.email)
                user.first_name = user_info.get('given_name', user.first_name)
                user.last_name = user_info.get('family_name', user.last_name)
                user.fayda_verified = True
                user.fayda_verification_date = timezone.now()
                user.save()
                
                # Generate eMedID for users without one
                if not user.emed_id:
                    from users.services import EMedIDService
                    emed_id = EMedIDService.assign_emed_id_to_user(user)
                    print(f"✅ Generated eMedID {emed_id} for user {user.fayda_id}")
                
                # Log the registration error
                print(f"⚠️ Patient registration failed for {fayda_id}: {str(reg_error)}")
            
            # Create verification record
            FaydaVerification.objects.create(
                user=user,
                fayda_id=fayda_id,
                verification_method='oidc',
                verification_status='success',
                verification_data={
                    'user_info': user_info,
                    'token_response': auth_result['token_response']
                }
            )
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh),
                'user': UserSerializer(user).data,
                'user_info': user_info
            })
        
    except Exception as e:
        return Response({'error': str(e)}, 
                       status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_roles(request):
    """Get all roles for the authenticated user"""
    try:
        user = request.user
        roles_data = RoleManagementService.get_user_roles_data(user)
        
        return Response(roles_data)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def switch_role(request):
    """Switch user's active role"""
    try:
        role_id = request.data.get('role')
        user = request.user
        
        if not role_id:
            return Response({'error': 'Role is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Verify user has this role
        if not user.has_role(role_id):
            return Response({'error': 'Role not assigned to user'}, status=status.HTTP_403_FORBIDDEN)
        
        # Update primary role status in UserRole model
        user.user_roles.filter(is_primary=True).update(is_primary=False)
        user.user_roles.filter(role=role_id).update(is_primary=True)
        
        # Update session with new role (for backward compatibility)
        request.session['current_role'] = role_id
        print(f"DEBUG: Switched user {user.username} to role: {role_id}")
        print(f"DEBUG: Session current_role set to: {request.session.get('current_role')}")
        
        # Get role data for response
        role_data = RoleManagementService.get_user_roles_data(user)
        current_role = next((r for r in role_data['roles'] if r['id'] == role_id), None)
        
        # Generate new JWT token with role information
        from rest_framework_simplejwt.tokens import RefreshToken
        refresh = RefreshToken.for_user(user)
        
        # Add role information to the token
        refresh['current_role'] = role_id
        refresh['user_roles'] = [ur.role for ur in user.user_roles.filter(is_active=True)]
        
        return Response({
            'message': f'Switched to {role_id} role',
            'current_role': role_id,
            'role_data': current_role,
            'route': current_role['route'] if current_role else None,
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh)
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def assign_roles(request):
    """Assign roles to a user (admin only)"""
    try:
        user_id = request.data.get('user_id')
        roles = request.data.get('roles', [])
        reason = request.data.get('reason', '')
        
        if not user_id:
            return Response({'error': 'User ID is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not roles:
            return Response({'error': 'At least one role is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if current user is admin
        if not request.user.has_role('admin'):
            return Response({'error': 'Admin role required'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get target user
        try:
            target_user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Assign roles
        assigned_roles = RoleManagementService.assign_roles_to_user(
            user=target_user,
            roles=roles,
            assigned_by=request.user,
            reason=reason
        )
        
        # Get updated role data
        roles_data = RoleManagementService.get_user_roles_data(target_user)
        
        return Response({
            'message': f'Successfully assigned {len(assigned_roles)} roles to {target_user.get_full_name()}',
            'assigned_roles': [role.role for role in assigned_roles],
            'user_roles': roles_data
        })
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_current_role(request):
    """Get user's current active role from session"""
    try:
        user = request.user
        current_role = request.session.get('current_role')
        
        # If no current role in session, use primary role
        if not current_role:
            primary_role = user.get_primary_role()
            if primary_role:
                current_role = primary_role.role
                request.session['current_role'] = current_role
        
        # Get role data
        roles_data = RoleManagementService.get_user_roles_data(user)
        current_role_data = next((r for r in roles_data['roles'] if r['id'] == current_role), None)
        
        return Response({
            'current_role': current_role,
            'role_data': current_role_data,
            'route': current_role_data['route'] if current_role_data else None
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Role Verification APIs
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_verification_requirements(request):
    """Get verification requirements for a specific role"""
    role = request.query_params.get('role')
    
    if not role:
        return Response({'error': 'Role parameter is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    requirements = RoleVerificationService.get_verification_requirements(role)
    
    return Response({
        'role': role,
        **requirements
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def request_role(request):
    """Request a new role"""
    try:
        serializer = RoleRequestSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            requested_role = serializer.validated_data['requested_role']
            reason = serializer.validated_data['reason']
            additional_info = serializer.validated_data.get('additional_info', {})
            
            # Create verification request
            verification_request = RoleVerificationService.create_verification_request(
                user=user,
                requested_role=requested_role,
                reason=reason,
                additional_info=additional_info
            )
            
            # Get requirements for response
            requirements = RoleVerificationService.get_verification_requirements(requested_role)
            
            return Response({
                'message': f'Role request submitted successfully',
                'request_id': verification_request.id,
                'status': verification_request.status,
                'requires_verification': requirements['requires_verification'],
                'required_documents': requirements['required_documents'],
                'verification_time': requirements['verification_time'],
            })
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_verification_requests(request):
    """Get all verification requests for the current user"""
    try:
        user = request.user
        requests = RoleVerificationService.get_user_verification_requests(user)
        
        serializer = RoleVerificationRequestSerializer(requests, many=True)
        return Response(serializer.data)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_verification_request_detail(request, request_id):
    """Get detailed information about a verification request"""
    try:
        verification_request = RoleVerificationRequest.objects.get(id=request_id)
        
        # Check if user has permission to view this request
        if verification_request.user != request.user and not request.user.has_role('admin'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        serializer = RoleVerificationRequestDetailSerializer(verification_request)
        return Response(serializer.data)
    except RoleVerificationRequest.DoesNotExist:
        return Response({'error': 'Verification request not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_verification_document(request, request_id):
    """Upload a document for verification request"""
    try:
        verification_request = RoleVerificationRequest.objects.get(id=request_id)
        
        # Check if user owns this request
        if verification_request.user != request.user:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # Check if request is still pending
        if verification_request.status != RoleVerificationRequest.Status.PENDING:
            return Response({'error': 'Cannot upload documents for non-pending requests'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Add request to the data
        data = request.data.copy()
        data['verification_request'] = request_id
        
        serializer = RoleVerificationDocumentSerializer(data=data)
        if serializer.is_valid():
            document = serializer.save()
            
            return Response({
                'message': 'Document uploaded successfully',
                'document_id': document.id,
                'document_name': document.document_name,
            })
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except RoleVerificationRequest.DoesNotExist:
        return Response({'error': 'Verification request not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_verification_document(request, request_id, document_id):
    """Delete a verification document"""
    try:
        verification_request = RoleVerificationRequest.objects.get(id=request_id)
        document = RoleVerificationDocument.objects.get(id=document_id, verification_request=verification_request)
        
        # Check if user owns this request
        if verification_request.user != request.user:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # Check if request is still pending
        if verification_request.status != RoleVerificationRequest.Status.PENDING:
            return Response({'error': 'Cannot delete documents for non-pending requests'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        document.delete()
        return Response({'message': 'Document deleted successfully'})
    except (RoleVerificationRequest.DoesNotExist, RoleVerificationDocument.DoesNotExist):
        return Response({'error': 'Request or document not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_verification_request(request, request_id):
    """Cancel a verification request"""
    try:
        verification_request = RoleVerificationRequest.objects.get(id=request_id)
        
        # Check if user owns this request
        if verification_request.user != request.user:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        RoleVerificationService.cancel_request(verification_request, request.user)
        
        return Response({'message': 'Verification request cancelled successfully'})
    except RoleVerificationRequest.DoesNotExist:
        return Response({'error': 'Verification request not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Admin APIs for verification management
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_pending_verification_requests(request):
    """Get all pending verification requests (admin only)"""
    try:
        # Check if user is admin
        if not request.user.has_role('admin'):
            return Response({'error': 'Admin role required'}, status=status.HTTP_403_FORBIDDEN)
        
        requests = RoleVerificationService.get_pending_verification_requests()
        serializer = RoleVerificationRequestSerializer(requests, many=True)
        
        return Response(serializer.data)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def get_all_verification_requests(request):
    """Get all role verification requests with filtering"""
    try:
        # Get query parameters
        status_filter = request.GET.get('status')
        role_filter = request.GET.get('role')
        search = request.GET.get('search')
        
        # Start with all verification requests
        queryset = RoleVerificationRequest.objects.select_related('user', 'reviewed_by').prefetch_related('documents')
        
        # Apply filters
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        if role_filter:
            queryset = queryset.filter(requested_role=role_filter)
        
        if search:
            queryset = queryset.filter(
                Q(user__first_name__icontains=search) |
                Q(user__last_name__icontains=search) |
                Q(user__email__icontains=search) |
                Q(requested_role__icontains=search)
            )
        
        # Order by submitted date (newest first)
        queryset = queryset.order_by('-created_at')
        
        # Pagination
        paginator = StandardResultsSetPagination()
        paginated_queryset = paginator.paginate_queryset(queryset, request)
        
        # Serialize the data
        serializer = RoleVerificationRequestSerializer(paginated_queryset, many=True)
        
        return Response({
            'success': True,
            'data': serializer.data,
            'count': paginator.page.paginator.count,
            'next': paginator.get_next_link(),
            'previous': paginator.get_previous_link(),
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def approve_verification_request(request, request_id):
    """Approve a verification request (admin only)"""
    try:
        # Check if user is admin
        if not request.user.has_role('admin'):
            return Response({'error': 'Admin role required'}, status=status.HTTP_403_FORBIDDEN)
        
        verification_request = RoleVerificationRequest.objects.get(id=request_id)
        
        # Check if request is pending
        if verification_request.status != RoleVerificationRequest.Status.PENDING:
            return Response({'error': 'Can only approve pending requests'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        serializer = RoleApprovalSerializer(data=request.data)
        if serializer.is_valid():
            admin_notes = serializer.validated_data.get('admin_notes', '')
            
            # Approve the request
            user_role = RoleVerificationService.approve_request(
                verification_request, 
                request.user, 
                admin_notes
            )
            
            return Response({
                'message': 'Verification request approved successfully',
                'user_role_id': user_role.id,
                'role': user_role.role,
            })
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except RoleVerificationRequest.DoesNotExist:
        return Response({'error': 'Verification request not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reject_verification_request(request, request_id):
    """Reject a verification request (admin only)"""
    try:
        # Check if user is admin
        if not request.user.has_role('admin'):
            return Response({'error': 'Admin role required'}, status=status.HTTP_403_FORBIDDEN)
        
        verification_request = RoleVerificationRequest.objects.get(id=request_id)
        
        # Check if request is pending
        if verification_request.status != RoleVerificationRequest.Status.PENDING:
            return Response({'error': 'Can only reject pending requests'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        serializer = RoleApprovalSerializer(data=request.data)
        if serializer.is_valid():
            rejection_reason = serializer.validated_data.get('rejection_reason', '')
            
            if not rejection_reason:
                return Response({'error': 'Rejection reason is required'}, 
                              status=status.HTTP_400_BAD_REQUEST)
            
            # Reject the request
            RoleVerificationService.reject_request(
                verification_request, 
                request.user, 
                rejection_reason
            )
            
            return Response({'message': 'Verification request rejected successfully'})
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except RoleVerificationRequest.DoesNotExist:
        return Response({'error': 'Verification request not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Permission Management APIs
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_permissions(request):
    """Get all permissions for the current user"""
    try:
        from .decorators import get_user_permissions_summary
        permissions_summary = get_user_permissions_summary(request.user)
        
        return Response({
            'user_id': request.user.id,
            'username': request.user.username,
            'roles': [role.role for role in request.user.get_roles()],
            **permissions_summary
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def check_permission(request):
    """Check if user has a specific permission"""
    try:
        permission_code = request.query_params.get('permission')
        resource_type = request.query_params.get('resource_type')
        resource_id = request.query_params.get('resource_id')
        action = request.query_params.get('action', 'read')
        
        if not permission_code and not resource_type:
            return Response({'error': 'Either permission or resource_type is required'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        if permission_code:
            has_permission = request.user.has_permission(permission_code)
            result = {'has_permission': has_permission, 'permission_code': permission_code}
        else:
            has_access = request.user.can_access_resource(resource_type, resource_id, action)
            result = {
                'has_access': has_access, 
                'resource_type': resource_type, 
                'resource_id': resource_id, 
                'action': action
            }
        
        return Response(result)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_role_permissions(request):
    """Get permissions for a specific role"""
    try:
        role = request.query_params.get('role')
        
        if not role:
            return Response({'error': 'Role parameter is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user has permission to view role permissions
        if not request.user.has_permission('role_management_read'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        role_permissions = PermissionService.get_role_permissions(role)
        
        permissions_data = []
        for permission in role_permissions:
            permissions_data.append({
                'code': permission.code,
                'name': permission.name,
                'description': permission.description,
                'category': permission.category,
                'action': permission.action,
                'resource': permission.resource,
            })
        
        return Response({
            'role': role,
            'permissions': permissions_data,
            'count': len(permissions_data)
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def assign_permission_to_role(request):
    """Assign a permission to a role (admin only)"""
    try:
        # Check if user has permission
        if not request.user.has_permission('permission_management_create'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        role = request.data.get('role')
        permission_code = request.data.get('permission_code')
        reason = request.data.get('reason', '')
        
        if not role or not permission_code:
            return Response({'error': 'Role and permission_code are required'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        role_permission = PermissionService.assign_permission_to_role(
            role=role,
            permission_code=permission_code,
            assigned_by=request.user,
            reason=reason
        )
        
        return Response({
            'message': f'Permission {permission_code} assigned to role {role}',
            'role_permission_id': role_permission.id,
        })
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def revoke_permission_from_role(request):
    """Revoke a permission from a role (admin only)"""
    try:
        # Check if user has permission
        if not request.user.has_permission('permission_management_delete'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        role = request.data.get('role')
        permission_code = request.data.get('permission_code')
        reason = request.data.get('reason', '')
        
        if not role or not permission_code:
            return Response({'error': 'Role and permission_code are required'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        role_permission = PermissionService.revoke_permission_from_role(
            role=role,
            permission_code=permission_code,
            revoked_by=request.user,
            reason=reason
        )
        
        return Response({
            'message': f'Permission {permission_code} revoked from role {role}',
            'role_permission_id': role_permission.id,
        })
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def assign_permission_to_user(request):
    """Assign a permission to a user (admin only)"""
    try:
        # Check if user has permission
        if not request.user.has_permission('permission_management_create'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        user_id = request.data.get('user_id')
        permission_code = request.data.get('permission_code')
        is_granted = request.data.get('is_granted', True)
        reason = request.data.get('reason', '')
        expiry_date = request.data.get('expiry_date')
        
        if not user_id or not permission_code:
            return Response({'error': 'user_id and permission_code are required'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        try:
            target_user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        user_permission = PermissionService.assign_permission_to_user(
            user=target_user,
            permission_code=permission_code,
            is_granted=is_granted,
            assigned_by=request.user,
            reason=reason,
            expiry_date=expiry_date
        )
        
        return Response({
            'message': f'Permission {permission_code} assigned to user {target_user.username}',
            'user_permission_id': user_permission.id,
        })
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def revoke_permission_from_user(request):
    """Revoke a permission from a user (admin only)"""
    try:
        # Check if user has permission
        if not request.user.has_permission('permission_management_delete'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        user_id = request.data.get('user_id')
        permission_code = request.data.get('permission_code')
        reason = request.data.get('reason', '')
        
        if not user_id or not permission_code:
            return Response({'error': 'user_id and permission_code are required'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        try:
            target_user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        user_permission = PermissionService.revoke_permission_from_user(
            user=target_user,
            permission_code=permission_code,
            revoked_by=request.user,
            reason=reason
        )
        
        return Response({
            'message': f'Permission {permission_code} revoked from user {target_user.username}',
            'user_permission_id': user_permission.id,
        })
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_all_permissions(request):
    """Get all system permissions (admin only)"""
    try:
        # Check if user has permission
        if not request.user.has_permission('permission_management_read'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        permissions = Permission.objects.all().order_by('category', 'resource', 'action')
        
        permissions_data = []
        for permission in permissions:
            permissions_data.append({
                'id': permission.id,
                'code': permission.code,
                'name': permission.name,
                'description': permission.description,
                'category': permission.category,
                'action': permission.action,
                'resource': permission.resource,
                'is_system': permission.is_system,
                'is_dangerous': permission.is_dangerous,
                'requires_verification': permission.requires_verification,
            })
        
        return Response({
            'permissions': permissions_data,
            'count': len(permissions_data)
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def initialize_permissions(request):
    """Initialize default system permissions (admin only)"""
    try:
        # Check if user has permission
        if not request.user.has_permission('permission_management_create'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # Create default permissions
        created_permissions = PermissionService.create_default_permissions()
        
        # Assign default role permissions
        assigned_permissions = PermissionService.assign_default_role_permissions()
        
        return Response({
            'message': 'System permissions initialized successfully',
            'created_permissions': len(created_permissions),
            'assigned_role_permissions': len(assigned_permissions),
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_permission_details(request, user_id):
    """Get detailed permission information for a user (admin only)"""
    try:
        # Check if user has permission
        if not request.user.has_permission('user_management_read'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        try:
            target_user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Get user permissions summary
        permissions_summary = PermissionService.get_user_permissions_summary(target_user)
        
        # Get user roles
        user_roles = target_user.get_roles()
        roles_data = []
        for role in user_roles:
            roles_data.append({
                'role': role.role,
                'is_primary': role.is_primary,
                'is_verified': role.is_verified,
                'assigned_date': role.assigned_date.isoformat() if role.assigned_date else None,
            })
        
        # Get individual user permissions
        user_permissions = UserPermission.objects.filter(user=target_user, is_active=True)
        individual_permissions = []
        for user_perm in user_permissions:
            individual_permissions.append({
                'permission_code': user_perm.permission.code,
                'permission_name': user_perm.permission.name,
                'is_granted': user_perm.is_granted,
                'assigned_date': user_perm.assigned_date.isoformat() if user_perm.assigned_date else None,
                'expiry_date': user_perm.expiry_date.isoformat() if user_perm.expiry_date else None,
                'is_expired': user_perm.is_expired(),
            })
        
        return Response({
            'user_id': target_user.id,
            'username': target_user.username,
            'email': target_user.email,
            'roles': roles_data,
            'individual_permissions': individual_permissions,
            **permissions_summary
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Audit & Compliance APIs
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_audit_logs(request):
    """Get audit logs with filtering"""
    try:
        # Check if user has permission
        if not request.user.has_permission('audit_log_read'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get filter parameters
        user_id = request.query_params.get('user_id')
        action = request.query_params.get('action')
        severity = request.query_params.get('severity')
        resource_type = request.query_params.get('resource_type')
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        page = int(request.query_params.get('page', 1))
        page_size = min(int(request.query_params.get('page_size', 50)), 100)
        
        # Build queryset
        queryset = AuditLog.objects.all()
        
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        if action:
            queryset = queryset.filter(action=action)
        if severity:
            queryset = queryset.filter(severity=severity)
        if resource_type:
            queryset = queryset.filter(resource_type=resource_type)
        if start_date:
            queryset = queryset.filter(timestamp__gte=start_date)
        if end_date:
            queryset = queryset.filter(timestamp__lte=end_date)
        
        # Pagination
        total_count = queryset.count()
        start_index = (page - 1) * page_size
        end_index = start_index + page_size
        
        audit_logs = queryset[start_index:end_index]
        
        # Serialize data
        logs_data = []
        for log in audit_logs:
            logs_data.append({
                'id': log.id,
                'user': log.user.username if log.user else 'System',
                'action': log.action,
                'severity': log.severity,
                'resource_type': log.resource_type,
                'resource_id': log.resource_id,
                'resource_name': log.resource_name,
                'description': log.description,
                'ip_address': log.ip_address,
                'timestamp': log.timestamp.isoformat(),
                'metadata': log.metadata,
            })
        
        return Response({
            'success': True,
            'data': logs_data,
            'count': total_count,
            'page': page,
            'page_size': page_size,
            'total_pages': (total_count + page_size - 1) // page_size,
        })
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_data_access_logs(request):
    """Get data access logs for HIPAA compliance"""
    try:
        # Check if user has permission
        if not request.user.has_permission('audit_log_read'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get filter parameters
        user_id = request.query_params.get('user_id')
        patient_id = request.query_params.get('patient_id')
        data_type = request.query_params.get('data_type')
        access_type = request.query_params.get('access_type')
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        page = int(request.query_params.get('page', 1))
        page_size = min(int(request.query_params.get('page_size', 50)), 100)
        
        # Build queryset
        queryset = DataAccessLog.objects.all()
        
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        if data_type:
            queryset = queryset.filter(data_type=data_type)
        if access_type:
            queryset = queryset.filter(access_type=access_type)
        if start_date:
            queryset = queryset.filter(access_time__gte=start_date)
        if end_date:
            queryset = queryset.filter(access_time__lte=end_date)
        
        # Pagination
        total_count = queryset.count()
        start_index = (page - 1) * page_size
        end_index = start_index + page_size
        
        access_logs = queryset[start_index:end_index]
        
        # Serialize data
        logs_data = []
        for log in access_logs:
            logs_data.append({
                'id': log.id,
                'user': log.user.username,
                'access_type': log.access_type,
                'data_type': log.data_type,
                'patient_id': log.patient_id,
                'patient_name': log.patient_name,
                'resource_id': log.resource_id,
                'resource_summary': log.resource_summary,
                'purpose': log.purpose,
                'clinical_justification': log.clinical_justification,
                'ip_address': log.ip_address,
                'access_time': log.access_time.isoformat(),
                'duration_seconds': log.duration_seconds,
            })
        
        return Response({
            'data_access_logs': logs_data,
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total_count': total_count,
                'total_pages': (total_count + page_size - 1) // page_size,
            }
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_consent_logs(request):
    """Get consent management logs"""
    try:
        # Check if user has permission
        if not request.user.has_permission('audit_log_read'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get filter parameters
        user_id = request.query_params.get('user_id')
        patient_id = request.query_params.get('patient_id')
        consent_type = request.query_params.get('consent_type')
        consent_action = request.query_params.get('consent_action')
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        page = int(request.query_params.get('page', 1))
        page_size = min(int(request.query_params.get('page_size', 50)), 100)
        
        # Build queryset
        queryset = ConsentLog.objects.all()
        
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        if consent_type:
            queryset = queryset.filter(consent_type=consent_type)
        if consent_action:
            queryset = queryset.filter(consent_action=consent_action)
        if start_date:
            queryset = queryset.filter(timestamp__gte=start_date)
        if end_date:
            queryset = queryset.filter(timestamp__lte=end_date)
        
        # Pagination
        total_count = queryset.count()
        start_index = (page - 1) * page_size
        end_index = start_index + page_size
        
        consent_logs = queryset[start_index:end_index]
        
        # Serialize data
        logs_data = []
        for log in consent_logs:
            logs_data.append({
                'id': log.id,
                'user': log.user.username,
                'consent_type': log.consent_type,
                'consent_action': log.consent_action,
                'patient_id': log.patient_id,
                'patient_name': log.patient_name,
                'consent_id': log.consent_id,
                'consent_version': log.consent_version,
                'valid_from': log.valid_from.isoformat() if log.valid_from else None,
                'valid_until': log.valid_until.isoformat() if log.valid_until else None,
                'witnessed_by': log.witnessed_by.username if log.witnessed_by else None,
                'signature_method': log.signature_method,
                'timestamp': log.timestamp.isoformat(),
            })
        
        return Response({
            'consent_logs': logs_data,
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total_count': total_count,
                'total_pages': (total_count + page_size - 1) // page_size,
            }
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_compliance_report(request):
    """Generate a compliance report"""
    try:
        # Check if user has permission
        if not request.user.has_permission('audit_log_export'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        report_type = request.data.get('report_type')
        title = request.data.get('title')
        description = request.data.get('description', '')
        period_start = request.data.get('period_start')
        period_end = request.data.get('period_end')
        tags = request.data.get('tags', [])
        metadata = request.data.get('metadata', {})
        
        if not all([report_type, title, period_start, period_end]):
            return Response({'error': 'Missing required fields'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Parse dates
        try:
            period_start = timezone.datetime.fromisoformat(period_start.replace('Z', '+00:00'))
            period_end = timezone.datetime.fromisoformat(period_end.replace('Z', '+00:00'))
        except ValueError:
            return Response({'error': 'Invalid date format'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Generate report
        report = AuditService.generate_compliance_report(
            report_type=report_type,
            title=title,
            description=description,
            period_start=period_start,
            period_end=period_end,
            generated_by=request.user,
            tags=tags,
            metadata=metadata
        )
        
        return Response({
            'message': 'Compliance report generated successfully',
            'report_id': report.id,
            'report_type': report.report_type,
            'status': report.status,
            'generated_at': report.generated_at.isoformat(),
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_compliance_reports(request):
    """Get compliance reports"""
    try:
        # Check if user has permission
        if not request.user.has_permission('audit_log_read'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get filter parameters
        report_type = request.query_params.get('report_type')
        status_filter = request.query_params.get('status')
        generated_by = request.query_params.get('generated_by')
        page = int(request.query_params.get('page', 1))
        page_size = min(int(request.query_params.get('page_size', 20)), 50)
        
        # Build queryset
        queryset = ComplianceReport.objects.all()
        
        if report_type:
            queryset = queryset.filter(report_type=report_type)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if generated_by:
            queryset = queryset.filter(generated_by__username=generated_by)
        
        # Pagination
        total_count = queryset.count()
        start_index = (page - 1) * page_size
        end_index = start_index + page_size
        
        reports = queryset[start_index:end_index]
        
        # Serialize data
        reports_data = []
        for report in reports:
            reports_data.append({
                'id': report.id,
                'report_type': report.report_type,
                'title': report.title,
                'description': report.description,
                'status': report.status,
                'report_period_start': report.report_period_start.isoformat(),
                'report_period_end': report.report_period_end.isoformat(),
                'generated_by': report.generated_by.username if report.generated_by else None,
                'generated_at': report.generated_at.isoformat(),
                'reviewed_by': report.reviewed_by.username if report.reviewed_by else None,
                'reviewed_at': report.reviewed_at.isoformat() if report.reviewed_at else None,
                'approved_by': report.approved_by.username if report.approved_by else None,
                'approved_at': report.approved_at.isoformat() if report.approved_at else None,
                'tags': report.tags,
            })
        
        return Response({
            'compliance_reports': reports_data,
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total_count': total_count,
                'total_pages': (total_count + page_size - 1) // page_size,
            }
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_compliance_report_detail(request, report_id):
    """Get detailed compliance report"""
    try:
        # Check if user has permission
        if not request.user.has_permission('audit_log_read'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        try:
            report = ComplianceReport.objects.get(id=report_id)
        except ComplianceReport.DoesNotExist:
            return Response({'error': 'Report not found'}, status=status.HTTP_404_NOT_FOUND)
        
        return Response({
            'id': report.id,
            'report_type': report.report_type,
            'title': report.title,
            'description': report.description,
            'status': report.status,
            'report_period_start': report.report_period_start.isoformat(),
            'report_period_end': report.report_period_end.isoformat(),
            'generated_by': report.generated_by.username if report.generated_by else None,
            'generated_at': report.generated_at.isoformat(),
            'reviewed_by': report.reviewed_by.username if report.reviewed_by else None,
            'reviewed_at': report.reviewed_at.isoformat() if report.reviewed_at else None,
            'review_notes': report.review_notes,
            'approved_by': report.approved_by.username if report.approved_by else None,
            'approved_at': report.approved_at.isoformat() if report.approved_at else None,
            'approval_notes': report.approval_notes,
            'tags': report.tags,
            'metadata': report.metadata,
            'report_data': report.report_data,
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def review_compliance_report(request, report_id):
    """Review a compliance report"""
    try:
        # Check if user has permission
        if not request.user.has_permission('audit_log_export'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        try:
            report = ComplianceReport.objects.get(id=report_id)
        except ComplianceReport.DoesNotExist:
            return Response({'error': 'Report not found'}, status=status.HTTP_404_NOT_FOUND)
        
        review_notes = request.data.get('review_notes', '')
        
        # Update report
        report.reviewed_by = request.user
        report.reviewed_at = timezone.now()
        report.review_notes = review_notes
        report.status = 'reviewed'
        report.save()
        
        return Response({
            'message': 'Report reviewed successfully',
            'report_id': report.id,
            'status': report.status,
            'reviewed_at': report.reviewed_at.isoformat(),
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def approve_compliance_report(request, report_id):
    """Approve a compliance report"""
    try:
        # Check if user has permission
        if not request.user.has_permission('audit_log_export'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        try:
            report = ComplianceReport.objects.get(id=report_id)
        except ComplianceReport.DoesNotExist:
            return Response({'error': 'Report not found'}, status=status.HTTP_404_NOT_FOUND)
        
        approval_notes = request.data.get('approval_notes', '')
        
        # Update report
        report.approved_by = request.user
        report.approved_at = timezone.now()
        report.approval_notes = approval_notes
        report.status = 'approved'
        report.save()
        
        return Response({
            'message': 'Report approved successfully',
            'report_id': report.id,
            'status': report.status,
            'approved_at': report.approved_at.isoformat(),
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def get_audit_summary(request):
    """Get system statistics for admin dashboard"""
    try:
        from healthcare.models import HealthcareFacility
        
        # Get basic counts
        total_users = User.objects.count()
        active_providers = User.objects.filter(
            roles__name__in=['doctor', 'nurse', 'pharmacist'],
            is_active=True
        ).distinct().count()
        registered_institutions = HealthcareFacility.objects.filter(is_active=True).count()
        
        # Get daily transactions (audit logs from today)
        today = timezone.now().date()
        daily_transactions = AuditLog.objects.filter(
            created_at__date=today
        ).count()
        
        # Get pending verifications
        pending_verifications = RoleVerificationRequest.objects.filter(status='pending').count()
        
        # Get total audit logs
        total_audit_logs = AuditLog.objects.count()
        
        # Calculate system uptime (simplified - could be enhanced with actual uptime tracking)
        system_uptime = 99.5  # Placeholder
        
        # Get last backup info (simplified - could be enhanced with actual backup tracking)
        last_backup = "2024-01-15 02:00:00 UTC"  # Placeholder
        
        return Response({
            'success': True,
            'data': {
                'totalUsers': total_users,
                'activeProviders': active_providers,
                'registeredInstitutions': registered_institutions,
                'dailyTransactions': daily_transactions,
                'pendingVerifications': pending_verifications,
                'totalAuditLogs': total_audit_logs,
                'systemUptime': system_uptime,
                'lastBackup': last_backup,
            }
        })
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def log_consent_activity(request):
    """Log consent activity manually"""
    try:
        # Check if user has permission
        if not request.user.has_permission('audit_log_create'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        consent_type = request.data.get('consent_type')
        consent_action = request.data.get('consent_action')
        patient_id = request.data.get('patient_id')
        patient_name = request.data.get('patient_name')
        consent_id = request.data.get('consent_id')
        consent_version = request.data.get('consent_version')
        consent_text = request.data.get('consent_text')
        valid_from = request.data.get('valid_from')
        valid_until = request.data.get('valid_until')
        witnessed_by_id = request.data.get('witnessed_by_id')
        witness_notes = request.data.get('witness_notes')
        signature_method = request.data.get('signature_method')
        
        if not all([consent_type, consent_action]):
            return Response({'error': 'Missing required fields'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Parse dates if provided
        if valid_from:
            valid_from = timezone.datetime.fromisoformat(valid_from.replace('Z', '+00:00'))
        if valid_until:
            valid_until = timezone.datetime.fromisoformat(valid_until.replace('Z', '+00:00'))
        
        # Get witnessed by user if specified
        witnessed_by = None
        if witnessed_by_id:
            try:
                witnessed_by = User.objects.get(id=witnessed_by_id)
            except User.DoesNotExist:
                return Response({'error': 'Witness user not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Log consent activity
        consent_log = AuditService.log_consent_activity(
            user=request.user,
            consent_type=consent_type,
            consent_action=consent_action,
            patient_id=patient_id,
            patient_name=patient_name,
            consent_id=consent_id,
            consent_version=consent_version,
            consent_text=consent_text,
            valid_from=valid_from,
            valid_until=valid_until,
            witnessed_by=witnessed_by,
            witness_notes=witness_notes,
            signature_method=signature_method,
            request=request
        )
        
        return Response({
            'message': 'Consent activity logged successfully',
            'consent_log_id': consent_log.id,
            'timestamp': consent_log.timestamp.isoformat(),
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Enhanced Registration Workflow Endpoints
@api_view(['POST'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def register_healthcare_provider(request):
    """
    Register a healthcare provider (Doctor, Nurse, Health Worker)
    
    Expected payload:
    {
        "fayda_id": "3126894653473958",
        "first_name": "Dr. John",
        "last_name": "Doe",
        "email": "john.doe@hospital.com",
        "phone_number": "+251912345678",
        "role": "doctor",
        "facility_id": 1,
        "license_number": "MD123456",
        "specialization": "Cardiology",
        "documents": [
            {
                "type": "medical_license",
                "name": "Medical License",
                "file": <file>,
                "size": 1024000,
                "mime_type": "application/pdf"
            }
        ]
    }
    """
    try:
        registration_service = RegistrationService()
        result = registration_service.register_healthcare_provider(
            registration_data=request.data,
            admin_user=request.user
        )
        
        return Response({
            'success': True,
            'message': f"Healthcare provider registered successfully",
            'data': result
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def register_pharmacist(request):
    """
    Register a pharmacist
    
    Expected payload:
    {
        "fayda_id": "6230247319356120",
        "first_name": "Jane",
        "last_name": "Smith",
        "email": "jane.smith@pharmacy.com",
        "phone_number": "+251912345679",
        "pharmacy_id": 2,
        "license_number": "PH123456",
        "documents": [
            {
                "type": "pharmacy_license",
                "name": "Pharmacy License",
                "file": <file>,
                "size": 1024000,
                "mime_type": "application/pdf"
            }
        ]
    }
    """
    try:
        registration_service = RegistrationService()
        result = registration_service.register_pharmacist(
            registration_data=request.data,
            admin_user=request.user
        )
        
        return Response({
            'success': True,
            'message': f"Pharmacist registered successfully",
            'data': result
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def register_patient(request):
    """
    Register a patient (automatic or self-registration)
    
    Expected payload:
    {
        "fayda_id": "3126894653473958",
        "consent_data": {
            "data_consent": true,
            "data_sharing_consent": true,
            "emergency_access_consent": true
        }
    }
    """
    try:
        registration_service = RegistrationService()
        result = registration_service.register_patient(
            fayda_id=request.data.get('fayda_id'),
            consent_data=request.data.get('consent_data', {})
        )
        
        return Response({
            'success': True,
            'message': f"Patient registered successfully",
            'data': result
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def register_system_admin(request):
    """
    Register a system admin or regional health manager
    
    Expected payload:
    {
        "fayda_id": "3126894653473958",
        "first_name": "Admin",
        "last_name": "User",
        "email": "admin@moh.gov.et",
        "phone_number": "+251912345680",
        "admin_level": "regional_manager",
        "region": "Addis Ababa",
        "credentials": {
            "documents": [
                {
                    "type": "moh_approval",
                    "name": "MoH Approval Document",
                    "file": <file>,
                    "size": 1024000,
                    "mime_type": "application/pdf"
                }
            ]
        }
    }
    """
    try:
        registration_service = RegistrationService()
        result = registration_service.register_system_admin(
            registration_data=request.data,
            super_admin_user=request.user
        )
        
        return Response({
            'success': True,
            'message': f"System admin registered successfully",
            'data': result
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_registration_status(request):
    """
    Get registration status for a Fayda ID
    
    Query params:
    - fayda_id: The Fayda ID to check
    """
    fayda_id = request.query_params.get('fayda_id')
    if not fayda_id:
        return Response({
            'success': False,
            'error': 'fayda_id parameter is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        registration_service = RegistrationService()
        status_data = registration_service.get_registration_status(fayda_id)
        
        return Response({
            'success': True,
            'data': status_data
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def auto_register_patient_on_fayda_login(request):
    """
    Automatically register patient when they first login with Fayda
    This endpoint is called after successful Fayda OIDC authentication
    """
    try:
        fayda_id = request.data.get('fayda_id')
        if not fayda_id:
            return Response({
                'success': False,
                'error': 'fayda_id is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        registration_service = RegistrationService()
        result = registration_service.register_patient(fayda_id)
        
        return Response({
            'success': True,
            'message': 'Patient auto-registered successfully',
            'data': result
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def create_user(request):
    """Create a new user"""
    try:
        # Extract data from request
        data = request.data.copy()
        
        # Validate required fields
        required_fields = ['first_name', 'last_name', 'email', 'fayda_id', 'roles']
        for field in required_fields:
            if not data.get(field):
                return Response({
                    'success': False,
                    'error': f'{field} is required'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user with email or fayda_id already exists
        if User.objects.filter(email=data['email']).exists():
            return Response({
                'success': False,
                'error': 'User with this email already exists'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if User.objects.filter(fayda_id=data['fayda_id']).exists():
            return Response({
                'success': False,
                'error': 'User with this Fayda ID already exists'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create user using RegistrationService
        registration_service = RegistrationService()
        user = registration_service.create_user(
            first_name=data['first_name'],
            last_name=data['last_name'],
            email=data['email'],
            fayda_id=data['fayda_id'],
            roles=data['roles'],
            is_active=data.get('is_active', True),
            phone_number=data.get('phone_number', ''),
            date_of_birth=data.get('date_of_birth'),
            gender=data.get('gender'),
            address=data.get('address', ''),
            emergency_contact=data.get('emergency_contact', ''),
            created_by=request.user
        )
        
        # Serialize and return response
        serializer = UserSerializer(user)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': 'User created successfully'
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def update_user(request, user_id):
    """Update an existing user"""
    try:
        # Get user
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({
                'success': False,
                'error': 'User not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Extract data from request
        data = request.data.copy()
        
        # Update user fields
        if 'first_name' in data:
            user.first_name = data['first_name']
        if 'last_name' in data:
            user.last_name = data['last_name']
        if 'email' in data:
            # Check if email is already taken by another user
            if User.objects.filter(email=data['email']).exclude(id=user_id).exists():
                return Response({
                    'success': False,
                    'error': 'Email is already taken by another user'
                }, status=status.HTTP_400_BAD_REQUEST)
            user.email = data['email']
        if 'fayda_id' in data:
            # Check if fayda_id is already taken by another user
            if User.objects.filter(fayda_id=data['fayda_id']).exclude(id=user_id).exists():
                return Response({
                    'success': False,
                    'error': 'Fayda ID is already taken by another user'
                }, status=status.HTTP_400_BAD_REQUEST)
            user.fayda_id = data['fayda_id']
        if 'is_active' in data:
            user.is_active = data['is_active']
        if 'phone_number' in data:
            user.phone_number = data['phone_number']
        if 'date_of_birth' in data:
            user.date_of_birth = data['date_of_birth']
        if 'gender' in data:
            user.gender = data['gender']
        if 'address' in data:
            user.address = data['address']
        if 'emergency_contact' in data:
            user.emergency_contact = data['emergency_contact']
        
        # Update roles if provided
        if 'roles' in data:
            # Clear existing roles and assign new ones
            user.roles.clear()
            for role_name in data['roles']:
                try:
                    role = UserRole.objects.get(name=role_name)
                    user.roles.add(role)
                except UserRole.DoesNotExist:
                    return Response({
                        'success': False,
                        'error': f'Role "{role_name}" does not exist'
                    }, status=status.HTTP_400_BAD_REQUEST)
        
        # Save user
        user.save()
        
        # Log the update
        AuditService.log_audit_event(
            user=request.user,
            action='user_updated',
            resource_type='user',
            resource_id=user.id,
            resource_name=f'{user.first_name} {user.last_name}',
            description=f'User updated by admin {request.user.get_full_name()}',
            ip_address=request.META.get('REMOTE_ADDR', ''),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            response_status=200
        )
        
        # Serialize and return response
        serializer = UserSerializer(user)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': 'User updated successfully'
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def delete_user(request, user_id):
    """Delete a user"""
    try:
        # Get user
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({
                'success': False,
                'error': 'User not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Prevent deletion of the current user
        if user.id == request.user.id:
            return Response({
                'success': False,
                'error': 'Cannot delete your own account'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Store user info for audit log
        user_name = f'{user.first_name} {user.last_name}'
        user_email = user.email
        
        # Delete user
        user.delete()
        
        # Log the deletion
        AuditService.log_audit_event(
            user=request.user,
            action='user_deleted',
            resource_type='user',
            resource_id=user_id,
            resource_name=user_name,
            description=f'User {user_name} ({user_email}) deleted by admin {request.user.get_full_name()}',
            ip_address=request.META.get('REMOTE_ADDR', ''),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            response_status=200
        )
        
        return Response({
            'success': True,
            'message': f'User {user_name} deleted successfully'
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def bulk_activate_users(request):
    """Bulk activate users"""
    try:
        user_ids = request.data.get('user_ids', [])
        if not user_ids:
            return Response({
                'success': False,
                'error': 'No user IDs provided'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get users and activate them
        users = User.objects.filter(id__in=user_ids)
        activated_count = 0
        
        for user in users:
            if not user.is_active:
                user.is_active = True
                user.save()
                activated_count += 1
        
        # Log the bulk action
        AuditService.log_audit_event(
            user=request.user,
            action='bulk_user_activation',
            resource_type='user',
            resource_id=None,
            resource_name='Multiple Users',
            description=f'Bulk activated {activated_count} users by admin {request.user.get_full_name()}',
            ip_address=request.META.get('REMOTE_ADDR', ''),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            response_status=200
        )
        
        return Response({
            'success': True,
            'message': f'{activated_count} users activated successfully',
            'activated_count': activated_count
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def bulk_deactivate_users(request):
    """Bulk deactivate users"""
    try:
        user_ids = request.data.get('user_ids', [])
        if not user_ids:
            return Response({
                'success': False,
                'error': 'No user IDs provided'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get users and deactivate them
        users = User.objects.filter(id__in=user_ids)
        deactivated_count = 0
        
        for user in users:
            if user.is_active and user.id != request.user.id:  # Don't deactivate self
                user.is_active = False
                user.save()
                deactivated_count += 1
        
        # Log the bulk action
        AuditService.log_audit_event(
            user=request.user,
            action='bulk_user_deactivation',
            resource_type='user',
            resource_id=None,
            resource_name='Multiple Users',
            description=f'Bulk deactivated {deactivated_count} users by admin {request.user.get_full_name()}',
            ip_address=request.META.get('REMOTE_ADDR', ''),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            response_status=200
        )
        
        return Response({
            'success': True,
            'message': f'{deactivated_count} users deactivated successfully',
            'deactivated_count': deactivated_count
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def bulk_delete_users(request):
    """Bulk delete users"""
    try:
        user_ids = request.data.get('user_ids', [])
        if not user_ids:
            return Response({
                'success': False,
                'error': 'No user IDs provided'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Prevent deletion of the current user
        if request.user.id in user_ids:
            return Response({
                'success': False,
                'error': 'Cannot delete your own account'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get users and delete them
        users = User.objects.filter(id__in=user_ids)
        deleted_count = 0
        deleted_users = []
        
        for user in users:
            user_name = f'{user.first_name} {user.last_name}'
            user_email = user.email
            deleted_users.append(f'{user_name} ({user_email})')
            user.delete()
            deleted_count += 1
        
        # Log the bulk action
        AuditService.log_audit_event(
            user=request.user,
            action='bulk_user_deletion',
            resource_type='user',
            resource_id=None,
            resource_name='Multiple Users',
            description=f'Bulk deleted {deleted_count} users by admin {request.user.get_full_name()}. Users: {", ".join(deleted_users)}',
            ip_address=request.META.get('REMOTE_ADDR', ''),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            response_status=200
        )
        
        return Response({
            'success': True,
            'message': f'{deleted_count} users deleted successfully',
            'deleted_count': deleted_count
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def export_users(request):
    """Export users data"""
    try:
        import csv
        from django.http import HttpResponse
        from io import StringIO
        
        # Get query parameters for filtering
        role = request.GET.get('role')
        status_filter = request.GET.get('status')
        search = request.GET.get('search')
        
        # Start with all users
        queryset = User.objects.all()
        
        # Apply filters
        if role:
            queryset = queryset.filter(user_roles__role=role)
        
        if status_filter:
            if status_filter == 'active':
                queryset = queryset.filter(is_active=True)
            elif status_filter == 'inactive':
                queryset = queryset.filter(is_active=False)
        
        if search:
            queryset = queryset.filter(
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(email__icontains=search) |
                Q(fayda_id__icontains=search)
            )
        
        # Order by date joined (newest first)
        queryset = queryset.order_by('-date_joined')
        
        # Create CSV response
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="users_export_{timezone.now().strftime("%Y%m%d_%H%M%S")}.csv"'
        
        # Create CSV writer
        writer = csv.writer(response)
        
        # Write header
        writer.writerow([
            'ID', 'First Name', 'Last Name', 'Email', 'Fayda ID', 'Roles', 
            'Status', 'Phone Number', 'Date of Birth', 'Gender', 'Address',
            'Emergency Contact', 'Date Joined', 'Last Login'
        ])
        
        # Write data
        for user in queryset:
            roles = ', '.join([role.role for role in user.user_roles.filter(is_active=True)])
            writer.writerow([
                user.id,
                user.first_name,
                user.last_name,
                user.email,
                user.fayda_id,
                roles,
                'Active' if user.is_active else 'Inactive',
                user.phone_number or '',
                user.date_of_birth.strftime('%Y-%m-%d') if user.date_of_birth else '',
                user.gender or '',
                user.address or '',
                user.emergency_contact or '',
                user.date_joined.strftime('%Y-%m-%d %H:%M:%S'),
                user.last_login.strftime('%Y-%m-%d %H:%M:%S') if user.last_login else ''
            ])
        
        # Log the export
        AuditService.log_audit_event(
            user=request.user,
            action='users_exported',
            resource_type='user',
            resource_id=None,
            resource_name='User Export',
            description=f'Exported {queryset.count()} users by admin {request.user.get_full_name()}',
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

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def export_audit_logs(request):
    """Export audit logs data"""
    try:
        import csv
        from django.http import HttpResponse
        
        # Get query parameters for filtering
        action = request.GET.get('action')
        user_id = request.GET.get('user_id')
        resource_type = request.GET.get('resource_type')
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        
        # Start with all audit logs
        queryset = AuditLog.objects.all()
        
        # Apply filters
        if action:
            queryset = queryset.filter(action=action)
        
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
        if resource_type:
            queryset = queryset.filter(resource_type=resource_type)
        
        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)
        
        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)
        
        # Order by created_at (newest first)
        queryset = queryset.order_by('-created_at')
        
        # Create CSV response
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="audit_logs_export_{timezone.now().strftime("%Y%m%d_%H%M%S")}.csv"'
        
        # Create CSV writer
        writer = csv.writer(response)
        
        # Write header
        writer.writerow([
            'ID', 'User', 'Action', 'Resource Type', 'Resource ID', 'Resource Name',
            'Description', 'IP Address', 'User Agent', 'Response Status', 'Created At'
        ])
        
        # Write data
        for log in queryset:
            writer.writerow([
                log.id,
                f'{log.user.first_name} {log.user.last_name}' if log.user else 'System',
                log.action,
                log.resource_type,
                log.resource_id,
                log.resource_name,
                log.description,
                log.ip_address,
                log.user_agent,
                log.response_status,
                log.created_at.strftime('%Y-%m-%d %H:%M:%S')
            ])
        
        # Log the export
        AuditService.log_audit_event(
            user=request.user,
            action='audit_logs_exported',
            resource_type='audit_log',
            resource_id=None,
            resource_name='Audit Logs Export',
            description=f'Exported {queryset.count()} audit logs by admin {request.user.get_full_name()}',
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

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def export_verifications(request):
    """Export role verification requests data"""
    try:
        import csv
        from django.http import HttpResponse
        
        # Get query parameters for filtering
        status_filter = request.GET.get('status')
        role = request.GET.get('role')
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        
        # Start with all verification requests
        queryset = RoleVerificationRequest.objects.all()
        
        # Apply filters
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        if role:
            queryset = queryset.filter(requested_role=role)
        
        if start_date:
            queryset = queryset.filter(submitted_at__date__gte=start_date)
        
        if end_date:
            queryset = queryset.filter(submitted_at__date__lte=end_date)
        
        # Order by submitted_at (newest first)
        queryset = queryset.order_by('-created_at')
        
        # Create CSV response
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="verifications_export_{timezone.now().strftime("%Y%m%d_%H%M%S")}.csv"'
        
        # Create CSV writer
        writer = csv.writer(response)
        
        # Write header
        writer.writerow([
            'ID', 'User', 'Email', 'Requested Role', 'Status', 'Submitted At',
            'Reviewed At', 'Reviewed By', 'Verification Notes', 'Documents Count'
        ])
        
        # Write data
        for verification in queryset:
            writer.writerow([
                verification.id,
                f'{verification.user.first_name} {verification.user.last_name}' if verification.user else 'Unknown',
                verification.user.email if verification.user else '',
                verification.requested_role,
                verification.status,
                verification.submitted_at.strftime('%Y-%m-%d %H:%M:%S'),
                verification.reviewed_at.strftime('%Y-%m-%d %H:%M:%S') if verification.reviewed_at else '',
                f'{verification.reviewed_by.first_name} {verification.reviewed_by.last_name}' if verification.reviewed_by else '',
                verification.verification_notes or '',
                verification.documents.count()
            ])
        
        # Log the export
        AuditService.log_audit_event(
            user=request.user,
            action='verifications_exported',
            resource_type='role_verification',
            resource_id=None,
            resource_name='Verifications Export',
            description=f'Exported {queryset.count()} verification requests by admin {request.user.get_full_name()}',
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

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_system_stats(request):
    """Get system statistics summary"""
    try:
        stats = {
            'total_users': User.objects.count(),
            'active_users': User.objects.filter(is_active=True).count(),
            'verified_users': User.objects.filter(fayda_verified=True).count(),
            'total_verification_requests': RoleVerificationRequest.objects.count(),
            'pending_verifications': RoleVerificationRequest.objects.filter(status='pending').count(),
            'total_audit_logs': AuditLog.objects.count(),
            'total_data_access_logs': DataAccessLog.objects.count(),
        }
        return Response({'success': True, 'data': stats})
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def export_system_stats(request):
    """Export system statistics for reporting"""
    try:
        # Get date range from query parameters
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        
        # Generate statistics
        stats = {
            'total_users': User.objects.count(),
            'active_users': User.objects.filter(is_active=True).count(),
            'verified_users': User.objects.filter(fayda_verified=True).count(),
            'total_verification_requests': RoleVerificationRequest.objects.count(),
            'pending_verifications': RoleVerificationRequest.objects.filter(status='pending').count(),
            'total_audit_logs': AuditLog.objects.count(),
            'total_data_access_logs': DataAccessLog.objects.count(),
        }
        
        # Add date-filtered stats if provided
        if start_date and end_date:
            from django.utils.dateparse import parse_date
            start = parse_date(start_date)
            end = parse_date(end_date)
            
            if start and end:
                stats.update({
                    'new_users_in_period': User.objects.filter(
                        date_joined__date__range=[start, end]
                    ).count(),
                    'verifications_in_period': RoleVerificationRequest.objects.filter(
                        created_at__date__range=[start, end]
                    ).count(),
                    'audit_logs_in_period': AuditLog.objects.filter(
                        timestamp__date__range=[start, end]
                    ).count(),
                })
        
        return Response({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# NEW AUTHENTICATION ENDPOINTS

@api_view(['POST'])
@permission_classes([AllowAny])
def emed_id_login(request):
    """Login with eMedID and PIN"""
    try:
        emed_id = request.data.get('emed_id')
        pin = request.data.get('pin')
        
        if not emed_id or not pin:
            return Response({
                'success': False,
                'error': 'eMedID and PIN are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Authenticate with eMedID and PIN
        user = PINAuthenticationService.authenticate_with_pin(emed_id, pin)
        
        if not user:
            return Response({
                'success': False,
                'error': 'Invalid eMedID or PIN'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        # Log the login
        AuditService.log_audit_event(
            user=user,
            action='login',
            severity='low',
            description=f'Login via eMedID: {emed_id}',
            request=request
        )
        
        return Response({
            'success': True,
            'data': {
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh),
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'emed_id': user.emed_id,
                    'fayda_id': user.fayda_id,
                    'roles': [role.role for role in user.get_roles()]
                }
            }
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

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def set_pin(request):
    """Set PIN for user"""
    try:
        pin = request.data.get('pin')
        
        if not pin:
            return Response({
                'success': False,
                'error': 'PIN is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Set PIN for current user
        PINAuthenticationService.set_user_pin(request.user, pin)
        
        # Log the action
        AuditService.log_audit_event(
            user=request.user,
            action='profile_update',
            severity='medium',
            description='PIN set successfully',
            request=request
        )
        
        return Response({
            'success': True,
            'message': 'PIN set successfully'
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

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_pin(request):
    """Change user's PIN"""
    try:
        current_pin = request.data.get('current_pin')
        new_pin = request.data.get('new_pin')
        
        if not current_pin or not new_pin:
            return Response({
                'success': False,
                'error': 'Current PIN and new PIN are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Verify current PIN
        if not PINAuthenticationService.verify_pin(request.user, current_pin):
            return Response({
                'success': False,
                'error': 'Current PIN is incorrect'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Set new PIN
        PINAuthenticationService.set_user_pin(request.user, new_pin)
        
        # Log the action
        AuditService.log_audit_event(
            user=request.user,
            action='profile_update',
            severity='medium',
            description='PIN changed successfully',
            request=request
        )
        
        return Response({
            'success': True,
            'message': 'PIN changed successfully'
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

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_my_emed_id(request):
    """Get user's eMedID"""
    try:
        if not request.user.emed_id:
            return Response({
                'success': False,
                'error': 'No eMedID assigned'
            }, status=status.HTTP_404_NOT_FOUND)
        
        return Response({
            'success': True,
            'data': {
                'emed_id': request.user.emed_id,
                'status': request.user.emed_id_status,
                'generated_at': request.user.emed_id_generated_at.isoformat() if request.user.emed_id_generated_at else None,
                'pin_set': bool(request.user.pin_hash),
                'pin_set_at': request.user.pin_set_at.isoformat() if request.user.pin_set_at else None
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_consent_token(request):
    """Generate consent token for data sharing"""
    try:
        patient_id = request.data.get('patient_id')
        granted_to_id = request.data.get('granted_to_id')
        facility_id = request.data.get('facility_id')
        purpose = request.data.get('purpose', '')
        duration_hours = request.data.get('duration_hours', 24)
        access_scope = request.data.get('access_scope', {})
        
        # Get patient
        try:
            patient = User.objects.get(id=patient_id)
        except User.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Patient not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Get granted_to user if specified
        granted_to = None
        if granted_to_id:
            try:
                granted_to = User.objects.get(id=granted_to_id)
            except User.DoesNotExist:
                return Response({
                    'success': False,
                    'error': 'Granted to user not found'
                }, status=status.HTTP_404_NOT_FOUND)
        
        # Get facility if specified
        facility = None
        if facility_id:
            try:
                from healthcare.models import HealthcareFacility
                facility = HealthcareFacility.objects.get(id=facility_id)
            except HealthcareFacility.DoesNotExist:
                return Response({
                    'success': False,
                    'error': 'Facility not found'
                }, status=status.HTTP_404_NOT_FOUND)
        
        # Create consent token
        token = TokenAccessService.create_consent_token(
            patient=patient,
            granted_by=request.user,
            granted_to=granted_to,
            facility=facility,
            access_scope=access_scope,
            purpose=purpose,
            duration_hours=duration_hours
        )
        
        return Response({
            'success': True,
            'data': {
                'token_id': token.token_id,
                'expires_at': token.expires_at,
                'purpose': token.purpose
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def use_access_token(request):
    """Use an access token to access patient data"""
    try:
        token_id = request.data.get('token_id')
        
        if not token_id:
            return Response({
                'success': False,
                'error': 'Token ID is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get client IP
        client_ip = request.META.get('REMOTE_ADDR', '127.0.0.1')
        
        # Use the token
        success = TokenAccessService.use_access_token(
            token_id=token_id,
            user=request.user,
            ip_address=client_ip
        )
        
        if not success:
            return Response({
                'success': False,
                'error': 'Invalid or expired token'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get token details
        token = TokenAccessService.validate_access_token(token_id, request.user)
        
        return Response({
            'success': True,
            'data': {
                'token_id': token.token_id,
                'patient_id': token.patient.id,
                'patient_name': f"{token.patient.first_name} {token.patient.last_name}",
                'access_scope': token.access_scope,
                'expires_at': token.expires_at
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_emergency_access(request):
    """Create emergency access to patient data"""
    try:
        patient_id = request.data.get('patient_id')
        emergency_type = request.data.get('emergency_type')
        emergency_description = request.data.get('emergency_description')
        clinical_justification = request.data.get('clinical_justification')
        facility_id = request.data.get('facility_id')
        data_types = request.data.get('data_types', ['emergency_info', 'medical_summary'])
        
        # Get patient
        try:
            patient = User.objects.get(id=patient_id)
        except User.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Patient not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Get facility if specified
        facility = None
        if facility_id:
            try:
                from healthcare.models import HealthcareFacility
                facility = HealthcareFacility.objects.get(id=facility_id)
            except HealthcareFacility.DoesNotExist:
                return Response({
                    'success': False,
                    'error': 'Facility not found'
                }, status=status.HTTP_404_NOT_FOUND)
        
        # Create emergency access
        result = EmergencyAccessService.create_emergency_access(
            patient=patient,
            accessed_by=request.user,
            emergency_type=emergency_type,
            emergency_description=emergency_description,
            clinical_justification=clinical_justification,
            facility=facility,
            data_types=data_types
        )
        
        return Response({
            'success': True,
            'data': {
                'token_id': result['token'].token_id,
                'emergency_log_id': result['emergency_log'].id,
                'expires_at': result['token'].expires_at
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def end_emergency_access(request):
    """End emergency access session"""
    try:
        emergency_log_id = request.data.get('emergency_log_id')
        
        if not emergency_log_id:
            return Response({
                'success': False,
                'error': 'Emergency log ID is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # End emergency access
        success = EmergencyAccessService.end_emergency_access(emergency_log_id)
        
        if not success:
            return Response({
                'success': False,
                'error': 'Emergency access not found or already ended'
            }, status=status.HTTP_404_NOT_FOUND)
        
        return Response({
            'success': True,
            'message': 'Emergency access ended successfully'
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_qr_code(request):
    """Generate QR code for patient data access"""
    try:
        patient_id = request.data.get('patient_id')
        qr_type = request.data.get('qr_type')
        duration_hours = request.data.get('duration_hours', 24)
        
        # Get patient
        try:
            patient = User.objects.get(id=patient_id)
        except User.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Patient not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Create access token first
        token = TokenAccessService.create_consent_token(
            patient=patient,
            granted_by=request.user,
            purpose=f"QR code access: {qr_type}",
            duration_hours=duration_hours
        )
        
        # Generate QR code
        qr_code = QRCodeService.generate_qr_code(
            patient=patient,
            qr_type=qr_type,
            access_token=token,
            duration_hours=duration_hours
        )
        
        return Response({
            'success': True,
            'data': {
                'qr_id': qr_code.qr_id,
                'qr_data': qr_code.qr_data,
                'expires_at': qr_code.expires_at
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def scan_qr_code(request):
    """Scan QR code to access patient data"""
    try:
        qr_id = request.data.get('qr_id')
        
        if not qr_id:
            return Response({
                'success': False,
                'error': 'QR ID is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Scan QR code
        qr_code = QRCodeService.scan_qr_code(qr_id, request.user)
        
        if not qr_code:
            return Response({
                'success': False,
                'error': 'Invalid or expired QR code'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': True,
            'data': {
                'patient_id': qr_code.patient.id,
                'patient_name': f"{qr_code.patient.first_name} {qr_code.patient.last_name}",
                'qr_type': qr_code.qr_type,
                'access_token_id': qr_code.access_token.token_id
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@require_role('admin')
def create_offline_token(request):
    """Create offline access token for health worker"""
    try:
        health_worker_id = request.data.get('health_worker_id')
        facility_id = request.data.get('facility_id')
        offline_scope = request.data.get('offline_scope')
        allowed_patients = request.data.get('allowed_patients', [])
        allowed_actions = request.data.get('allowed_actions', ['read'])
        duration_days = request.data.get('duration_days', 7)
        
        # Get health worker
        try:
            health_worker = User.objects.get(id=health_worker_id)
        except User.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Health worker not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Get facility
        try:
            from healthcare.models import HealthcareFacility
            facility = HealthcareFacility.objects.get(id=facility_id)
        except HealthcareFacility.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Facility not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Create offline token
        token = OfflineAccessService.create_offline_token(
            health_worker=health_worker,
            facility=facility,
            offline_scope=offline_scope,
            allowed_patients=allowed_patients,
            allowed_actions=allowed_actions,
            duration_days=duration_days
        )
        
        return Response({
            'success': True,
            'data': {
                'token_id': token.token_id,
                'expires_at': token.expires_at,
                'offline_scope': token.offline_scope
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def validate_offline_token(request):
    """Validate offline access token"""
    try:
        token_id = request.data.get('token_id')
        health_worker_id = request.data.get('health_worker_id')
        facility_id = request.data.get('facility_id')
        
        # Get health worker
        try:
            health_worker = User.objects.get(id=health_worker_id)
        except User.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Health worker not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Get facility
        try:
            from healthcare.models import HealthcareFacility
            facility = HealthcareFacility.objects.get(id=facility_id)
        except HealthcareFacility.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Facility not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Validate token
        token = OfflineAccessService.validate_offline_token(
            token_id=token_id,
            health_worker=health_worker,
            facility=facility
        )
        
        if not token:
            return Response({
                'success': False,
                'error': 'Invalid or expired offline token'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': True,
            'data': {
                'token_id': token.token_id,
                'offline_scope': token.offline_scope,
                'allowed_patients': token.allowed_patients,
                'allowed_actions': token.allowed_actions,
                'expires_at': token.expires_at
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def sync_offline_changes(request):
    """Sync offline changes back to main system"""
    try:
        token_id = request.data.get('token_id')
        changes = request.data.get('changes', [])
        
        if not token_id:
            return Response({
                'success': False,
                'error': 'Token ID is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Sync changes
        success = OfflineAccessService.sync_offline_changes(token_id, changes)
        
        if not success:
            return Response({
                'success': False,
                'error': 'Failed to sync offline changes'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': True,
            'message': 'Offline changes synced successfully'
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def assign_test_doctor_role(request):
    """Assign doctor role to user for testing purposes"""
    try:
        user_id = request.data.get('user_id')
        if not user_id:
            return Response({
                'success': False,
                'error': 'User ID is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get user
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({
                'success': False,
                'error': 'User not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Check if user already has doctor role
        if user.has_role('doctor'):
            return Response({
                'success': True,
                'message': 'User already has doctor role',
                'data': {
                    'user_id': user.id,
                    'username': user.username,
                    'roles': [role.role for role in user.get_roles()]
                }
            })
        
        # Create doctor role
        from users.models import UserRole
        doctor_role = UserRole.objects.create(
            user=user,
            role='doctor',
            is_primary=True,
            is_active=True,
            is_verified=True,
            assigned_reason='Test assignment for development'
        )
        
        return Response({
            'success': True,
            'message': 'Doctor role assigned successfully',
            'data': {
                'user_id': user.id,
                'username': user.username,
                'roles': [role.role for role in user.get_roles()]
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
