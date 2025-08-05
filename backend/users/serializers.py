from rest_framework import serializers
from .models import User, UserRole, FaydaVerification, UserSession, RoleVerificationRequest, RoleVerificationDocument

class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    roles = serializers.SerializerMethodField()
    pin_set = serializers.SerializerMethodField() # Add this line
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'fayda_id', 
                 'fayda_verified', 'phone_number', 'date_of_birth', 'roles', 
                 'data_consent', 'created_at', 'pin_set'] # Add 'pin_set' here
        read_only_fields = ['id', 'created_at', 'pin_set'] # Make 'pin_set' read-only
    
    def get_roles(self, obj):
        """Get user's active roles"""
        roles = obj.get_roles()
        return [
            {
                'id': role.role,
                'title': role.get_role_display(),
                'is_primary': role.is_primary,
                'is_verified': role.is_verified,
                'assigned_date': role.assigned_date.isoformat() if role.assigned_date else None,
            }
            for role in roles
        ]

    def get_pin_set(self, obj):
        """Check if the user has a PIN set"""
        return bool(obj.pin_hash) # Returns True if pin_hash is not empty, False otherwise

class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'confirm_password', 'first_name', 
                 'last_name', 'fayda_id', 'phone_number', 'date_of_birth']
    
    def validate(self, data):
        """Validate password confirmation"""
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError("Passwords don't match")
        return data
    
    def create(self, validated_data):
        """Create user with hashed password"""
        validated_data.pop('confirm_password')
        user = User.objects.create_user(**validated_data)
        return user

class LoginSerializer(serializers.Serializer):
    """Serializer for login"""
    fayda_id = serializers.CharField()
    verification_method = serializers.CharField()
    verification_data = serializers.JSONField(required=False)

class FaydaVerificationSerializer(serializers.ModelSerializer):
    """Serializer for Fayda verification"""
    
    class Meta:
        model = FaydaVerification
        fields = '__all__'
        read_only_fields = ['created_at']

class UserRoleSerializer(serializers.ModelSerializer):
    """Serializer for UserRole model"""
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    assigned_by_name = serializers.CharField(source='assigned_by.get_full_name', read_only=True)
    verified_by_name = serializers.CharField(source='verified_by.get_full_name', read_only=True)
    
    class Meta:
        model = UserRole
        fields = ['id', 'user', 'role', 'role_display', 'is_primary', 'is_active', 
                 'is_verified', 'assigned_by', 'assigned_by_name', 'assigned_date', 
                 'assigned_reason', 'verified_by', 'verified_by_name', 'verified_date', 
                 'verification_notes']
        read_only_fields = ['assigned_date', 'verified_date']

class RoleVerificationRequestSerializer(serializers.ModelSerializer):
    """Serializer for RoleVerificationRequest model"""
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    requested_role_display = serializers.CharField(source='get_requested_role_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    reviewed_by_name = serializers.CharField(source='reviewed_by.get_full_name', read_only=True)
    documents_count = serializers.SerializerMethodField()
    
    class Meta:
        model = RoleVerificationRequest
        fields = ['id', 'user', 'user_name', 'user_email', 'requested_role', 
                 'requested_role_display', 'request_type', 'status', 'status_display',
                 'reason', 'additional_info', 'reviewed_by', 'reviewed_by_name',
                 'review_date', 'admin_notes', 'rejection_reason', 'created_at',
                 'updated_at', 'documents_count']
        read_only_fields = ['id', 'created_at', 'updated_at', 'review_date']
    
    def get_documents_count(self, obj):
        """Get count of uploaded documents"""
        return obj.documents.count()
    
    def validate(self, data):
        """Validate verification request"""
        user = data.get('user')
        requested_role = data.get('requested_role')
        
        if user and requested_role:
            # Check if user already has this role
            if user.has_role(requested_role):
                raise serializers.ValidationError(f"User already has the {requested_role} role")
            
            # Check if there's already a pending request
            existing_request = RoleVerificationRequest.objects.filter(
                user=user,
                requested_role=requested_role,
                status=RoleVerificationRequest.Status.PENDING
            ).first()
            
            if existing_request:
                raise serializers.ValidationError(f"User already has a pending request for {requested_role} role")
        
        return data

class RoleVerificationDocumentSerializer(serializers.ModelSerializer):
    """Serializer for RoleVerificationDocument model"""
    document_type_display = serializers.CharField(source='get_document_type_display', read_only=True)
    verified_by_name = serializers.CharField(source='verified_by.get_full_name', read_only=True)
    
    class Meta:
        model = RoleVerificationDocument
        fields = ['id', 'verification_request', 'document_type', 'document_type_display',
                 'document_name', 'document_file', 'file_size', 'file_type', 'is_verified',
                 'verified_by', 'verified_by_name', 'verification_date', 'verification_notes',
                 'uploaded_at']
        read_only_fields = ['id', 'file_size', 'file_type', 'uploaded_at', 'verification_date']
    
    def validate_document_file(self, value):
        """Validate uploaded file"""
        # Check file size (max 10MB)
        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError("File size must be less than 10MB")
        
        # Check file type
        allowed_types = ['application/pdf', 'image/jpeg', 'image/png', 'image/jpg']
        if value.content_type not in allowed_types:
            raise serializers.ValidationError("Only PDF and image files are allowed")
        
        return value
    
    def create(self, validated_data):
        """Create document with file metadata"""
        document_file = validated_data['document_file']
        validated_data['file_size'] = document_file.size
        validated_data['file_type'] = document_file.content_type
        
        return super().create(validated_data)

class RoleVerificationRequestDetailSerializer(RoleVerificationRequestSerializer):
    """Detailed serializer for RoleVerificationRequest with documents"""
    documents = RoleVerificationDocumentSerializer(many=True, read_only=True)
    verification_requirements = serializers.SerializerMethodField()
    
    class Meta(RoleVerificationRequestSerializer.Meta):
        fields = RoleVerificationRequestSerializer.Meta.fields + ['documents', 'verification_requirements']
    
    def get_verification_requirements(self, obj):
        """Get verification requirements for the requested role"""
        from .services import RoleVerificationService
        return RoleVerificationService.get_verification_requirements(obj.requested_role)

class RoleRequestSerializer(serializers.Serializer):
    """Serializer for requesting a new role"""
    requested_role = serializers.CharField()
    reason = serializers.CharField()
    additional_info = serializers.JSONField(required=False, default=dict)

class RoleApprovalSerializer(serializers.Serializer):
    """Serializer for approving/rejecting role requests"""
    admin_notes = serializers.CharField(required=False, allow_blank=True)
    rejection_reason = serializers.CharField(required=False, allow_blank=True)

class VerificationRequirementsSerializer(serializers.Serializer):
    """Serializer for role verification requirements"""
    role = serializers.CharField()
    requires_verification = serializers.BooleanField()
    required_documents = serializers.ListField(child=serializers.CharField())
    verification_time = serializers.CharField()
    auto_approve = serializers.BooleanField() 