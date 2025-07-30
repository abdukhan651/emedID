from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from .models import User, FaydaVerification, UserSession
from .serializers import (UserSerializer, UserRegistrationSerializer, 
                         FaydaVerificationSerializer, LoginSerializer)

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
