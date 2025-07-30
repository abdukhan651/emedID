from rest_framework import serializers
from .models import User, FaydaVerification, UserSession

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 
                 'role', 'phone_number', 'fayda_id', 'fayda_verified', 
                 'profile_picture', 'address', 'emergency_contact']
        read_only_fields = ['fayda_verified', 'fayda_verification_date']

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    fayda_id = serializers.CharField(required=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'first_name', 'last_name',
                 'phone_number', 'fayda_id', 'role', 'date_of_birth']
    
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user

class FaydaVerificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = FaydaVerification
        fields = '__all__'
        read_only_fields = ['user', 'verification_status', 'created_at']

class LoginSerializer(serializers.Serializer):
    fayda_id = serializers.CharField()
    verification_method = serializers.ChoiceField(choices=['biometric', 'id_number', 'oidc'])
    verification_data = serializers.JSONField(required=False) 