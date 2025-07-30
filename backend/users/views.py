from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.utils import timezone
from .models import User, FaydaVerification, UserSession
from .serializers import (UserSerializer, UserRegistrationSerializer, 
                         FaydaVerificationSerializer, LoginSerializer)
from .services import FaydaOIDCService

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
        
        # Find or create user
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
