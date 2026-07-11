import jwt
import requests
import json
import base64
import secrets
import string
from datetime import datetime, timedelta, timezone
from django.conf import settings
from django.utils import timezone as django_timezone
from django.db import transaction
from django.core.exceptions import ValidationError
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateNumbers, RSAPublicNumbers
from django.db import models
from rest_framework_simplejwt.tokens import AccessToken
from users.models import UserRole, RoleVerificationRequest, RoleVerificationDocument

class FaydaOIDCService:
    """Service for handling Fayda OIDC authentication"""
    
    def __init__(self):
        self.client_id = settings.FAYDA_CLIENT_ID
        self.redirect_uri = settings.FAYDA_REDIRECT_URI
        self.authorization_endpoint = settings.FAYDA_AUTHORIZATION_ENDPOINT
        self.token_endpoint = settings.FAYDA_TOKEN_ENDPOINT
        self.userinfo_endpoint = settings.FAYDA_USERINFO_ENDPOINT
        self.private_key = settings.FAYDA_PRIVATE_KEY
        self.expiration_time = settings.FAYDA_EXPIRATION_TIME
        self.algorithm = settings.FAYDA_ALGORITHM
        
    def _decode_base64_url_safe(self, value):
        """Decode base64url-safe string to bytes"""
        # Add padding if needed
        padding = 4 - len(value) % 4
        if padding != 4:
            value += '=' * padding
        return base64.urlsafe_b64decode(value)
    
    def _create_private_key(self):
        """Create RSA private key from JWK and return key and kid"""
        try:
            print(f"🔍 Private Key Creation Debug:")
            print(f"   Raw Private Key Length: {len(self.private_key)}")
            print(f"   Private Key (first 100 chars): {self.private_key[:100]}...")
            
            # First, try to decode base64 if the private key is base64-encoded
            try:
                # Check if it's base64-encoded by trying to decode it
                decoded_key = base64.b64decode(self.private_key)
                private_key_data = json.loads(decoded_key.decode('utf-8'))
                print(f"   ✅ Successfully decoded base64 and parsed JSON")
            except (base64.binascii.Error, UnicodeDecodeError, json.JSONDecodeError) as e:
                print(f"   ⚠️ Base64 decode failed: {e}")
                # If base64 decoding fails, try to parse as direct JSON
                cleaned_key = self.private_key.replace('\n', '').replace('\r', '')
                private_key_data = json.loads(cleaned_key)
                print(f"   ✅ Successfully parsed as direct JSON")

            # Extract kid
            kid = private_key_data.get('kid')
            if not kid:
                print(f"   ❌ KID not found in private key JSON")
                raise Exception("kid (Key ID) not found in private key JSON")
            
            print(f"   ✅ KID extracted: {kid}")
            print(f"   JWK Keys present: {list(private_key_data.keys())}")
            
            # Decode the components
            n = int.from_bytes(self._decode_base64_url_safe(private_key_data['n']), 'big')
            e = int.from_bytes(self._decode_base64_url_safe(private_key_data['e']), 'big')
            d = int.from_bytes(self._decode_base64_url_safe(private_key_data['d']), 'big')
            p = int.from_bytes(self._decode_base64_url_safe(private_key_data['p']), 'big')
            q = int.from_bytes(self._decode_base64_url_safe(private_key_data['q']), 'big')
            dp = int.from_bytes(self._decode_base64_url_safe(private_key_data['dp']), 'big')
            dq = int.from_bytes(self._decode_base64_url_safe(private_key_data['dq']), 'big')
            qi = int.from_bytes(self._decode_base64_url_safe(private_key_data['qi']), 'big')
            
            print(f"   ✅ All JWK components decoded successfully")
            
            # Create RSA private numbers
            private_numbers = RSAPrivateNumbers(
                p=p,
                q=q,
                d=d,
                dmp1=dp,
                dmq1=dq,
                iqmp=qi,
                public_numbers=RSAPublicNumbers(e=e, n=n)
            )
            
            private_key = private_numbers.private_key()
            print(f"   ✅ RSA private key created successfully")
            print(f"   Key size: {private_key.key_size} bits")
            
            return private_key, kid
        except Exception as e:
            print(f"   ❌ Private key creation failed: {str(e)}")
            raise Exception(f"Failed to create private key: {str(e)}")
        
    def generate_client_assertion(self):
        """Generate JWT client assertion for OAuth"""
        try:
            now = datetime.utcnow()
            private_key, kid = self._create_private_key()

            headers = {
                'kid': kid
            }
            
            payload = {
                'iss': self.client_id,
                'sub': self.client_id,
                'aud': self.token_endpoint,
                'iat': int(now.timestamp()),
                'exp': int((now + timedelta(minutes=self.expiration_time)).timestamp()),
                'jti': f"{now.timestamp()}"
            }
            
            # Enhanced debugging for JWT generation
            print(f"🔍 JWT Generation Debug:")
            print(f"   Client ID: {self.client_id}")
            print(f"   Token Endpoint: {self.token_endpoint}")
            print(f"   Algorithm: {self.algorithm}")
            print(f"   Expiration Time: {self.expiration_time} minutes")
            print(f"   Current Time (UTC): {now}")
            print(f"   IAT Timestamp: {int(now.timestamp())}")
            print(f"   EXP Timestamp: {int((now + timedelta(minutes=self.expiration_time)).timestamp())}")
            print(f"   JTI: {now.timestamp()}")
            print(f"   KID: {kid}")
            print(f"   Headers: {headers}")
            print(f"   Payload: {payload}")
            
            # Generate JWT
            jwt_token = jwt.encode(payload, private_key, algorithm=self.algorithm, headers=headers)
            
            # Decode and verify the JWT structure
            try:
                decoded_header = jwt.get_unverified_header(jwt_token)
                decoded_payload = jwt.decode(jwt_token, options={"verify_signature": False})
                print(f"   Generated JWT Header: {decoded_header}")
                print(f"   Generated JWT Payload: {decoded_payload}")
                print(f"   JWT Token (first 100 chars): {jwt_token[:100]}...")
            except Exception as decode_error:
                print(f"   ⚠️ JWT Decode Error: {decode_error}")
            
            return jwt_token
        except Exception as e:
            print(f"   ❌ JWT Generation Error: {str(e)}")
            raise Exception(f"Failed to generate client assertion: {str(e)}")
    
    def get_authorization_url(self, state=None):
        """Generate authorization URL for Fayda login"""
        if not state:
            import secrets
            state = secrets.token_urlsafe(32)
            
        params = {
            'response_type': 'code',
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'scope': 'openid profile',
            'state': state
        }
        
        query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
        return f"{self.authorization_endpoint}?{query_string}", state
    
    def exchange_code_for_token(self, authorization_code):
        """Exchange authorization code for access token"""
        try:
            client_assertion = self.generate_client_assertion()
            
            data = {
                'grant_type': 'authorization_code',
                'code': authorization_code,
                'redirect_uri': self.redirect_uri,
                'client_assertion_type': settings.FAYDA_CLIENT_ASSERTION_TYPE,
                'client_assertion': client_assertion
            }
            
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            # Enhanced debug logging
            print(f"🔍 Token Exchange Request Debug:")
            print(f"   URL: {self.token_endpoint}")
            print(f"   Client ID: {self.client_id}")
            print(f"   Redirect URI: {self.redirect_uri}")
            print(f"   Assertion Type: {settings.FAYDA_CLIENT_ASSERTION_TYPE}")
            print(f"   Authorization Code: {authorization_code}")
            print(f"   Request Headers: {headers}")
            print(f"   Request Data: {data}")
            print(f"   Client Assertion Length: {len(client_assertion)}")
            print(f"   Client Assertion (first 100 chars): {client_assertion[:100]}...")
            
            response = requests.post(self.token_endpoint, data=data, headers=headers)
            
            print(f"🔍 Token Exchange Response Debug:")
            print(f"   Status Code: {response.status_code}")
            print(f"   Response Headers: {dict(response.headers)}")
            print(f"   Response Body: {response.text}")
            print(f"   Response URL: {response.url}")
            print(f"   Response Encoding: {response.encoding}")
            
            if response.status_code != 200:
                # Enhanced error parsing
                print(f"❌ Token Exchange Failed:")
                print(f"   Status Code: {response.status_code}")
                print(f"   Response Headers: {dict(response.headers)}")
                print(f"   Full Response Body: {response.text}")
                
                # Try to parse error response
                try:
                    error_data = response.json()
                    print(f"   Parsed Error Data: {error_data}")
                    error_msg = error_data.get('error_description', error_data.get('error', 'Unknown error'))
                    error_code = error_data.get('error', 'unknown_error')
                    print(f"   Error Code: {error_code}")
                    print(f"   Error Description: {error_msg}")
                    raise Exception(f"Token exchange failed: {response.status_code} - {error_code}: {error_msg}")
                except json.JSONDecodeError:
                    print(f"   Could not parse response as JSON")
                    raise Exception(f"Token exchange failed: {response.status_code} - {response.text}")
                except Exception as parse_error:
                    print(f"   Error parsing response: {parse_error}")
                    raise Exception(f"Token exchange failed: {response.status_code} - {response.text}")
                
            return response.json()
        except Exception as e:
            print(f"❌ Token Exchange Exception: {str(e)}")
            raise Exception(f"Failed to exchange code for token: {str(e)}")
    
    def get_user_info(self, access_token):
        """Get user information from Fayda"""
        try:
            headers = {'Authorization': f'Bearer {access_token}'}
            response = requests.get(self.userinfo_endpoint, headers=headers)
            
            if response.status_code != 200:
                raise Exception(f"User info request failed: {response.status_code} - {response.text}")
                
            return response.json()
        except Exception as e:
            raise Exception(f"Failed to get user info: {str(e)}")
    
    def verify_fayda_id(self, fayda_id):
        """Verify a Fayda ID using Fayda API"""
        try:
            # This would integrate with actual Fayda verification API
            # For now, we'll simulate verification with test IDs
            test_ids = [
                getattr(settings, 'FAYDA_TEST_ID_1', '3126894653473958'),
                getattr(settings, 'FAYDA_TEST_ID_2', '6230247319356120')
            ]
            
            if fayda_id in test_ids:
                return True, {
                    "verified": True,
                    "user_info": {
                        "name": f"Test User {fayda_id[-4:]}",
                        "fayda_id": fayda_id,
                        "status": "active"
                    }
                }
            else:
                # In production, this would call the actual Fayda API
                # For now, we'll assume any valid-looking ID is verified
                if len(fayda_id) == 16 and fayda_id.isdigit():
                    return True, {
                        "verified": True,
                        "user_info": {
                            "name": f"User {fayda_id[-4:]}",
                            "fayda_id": fayda_id,
                            "status": "active"
                        }
                    }
                else:
                    return False, {"error": "Invalid Fayda ID format"}
                    
        except Exception as e:
            return False, {"error": str(e)}
    
    def get_user_profile(self, fayda_id):
        """Get user profile information from Fayda"""
        try:
            verified, user_info = self.verify_fayda_id(fayda_id)
            if verified:
                return user_info.get('user_info', {})
            else:
                return None
        except Exception as e:
            return None
    
    def validate_professional_credentials(self, fayda_id, credentials):
        """Validate professional credentials against Fayda database"""
        try:
            # This would integrate with Fayda's professional credential verification
            # For now, we'll simulate validation
            verified, user_info = self.verify_fayda_id(fayda_id)
            if not verified:
                return False, {"error": "Fayda ID not verified"}
            
            # Simulate credential validation
            if credentials.get('license_number') and credentials.get('specialization'):
                return True, {
                    "verified": True,
                    "credentials": {
                        "license_number": credentials.get('license_number'),
                        "specialization": credentials.get('specialization'),
                        "status": "active"
                    }
                }
            else:
                return False, {"error": "Missing required credentials"}
                
        except Exception as e:
            return False, {"error": str(e)}
    
    def authenticate_user(self, authorization_code, state=None):
        """Complete OIDC authentication flow"""
        try:
            # Check if we're in test mode (for development)
            if getattr(settings, 'FAYDA_TEST_MODE', False):
                print("🧪 Running in test mode - simulating successful authentication")
                return self._simulate_authentication(authorization_code)
            
            # Exchange code for token
            token_response = self.exchange_code_for_token(authorization_code)
            
            if 'access_token' not in token_response:
                raise Exception("No access token received")
            
            # Get user info
            user_info = self.get_user_info(token_response['access_token'])
            
            return {
                'token_response': token_response,
                'user_info': user_info
            }
        except Exception as e:
            # If OIDC fails, try fallback authentication for development
            if getattr(settings, 'FAYDA_FALLBACK_AUTH', False):
                print(f"⚠️ OIDC authentication failed: {str(e)}")
                print("🔄 Trying fallback authentication...")
                return self._simulate_authentication(authorization_code)
            else:
                raise Exception(f"Authentication failed: {str(e)}")
    
    def _simulate_authentication(self, authorization_code):
        """Simulate successful authentication for testing"""
        # Generate a mock user info based on the authorization code
        mock_fayda_id = f"312689465347{hash(authorization_code) % 10000:04d}"
        
        # Try to register the user with proper roles
        try:
            # Import here to avoid circular import issues
            from django.contrib.auth import get_user_model
            User = get_user_model()
            
            # Check if user already exists
            if not User.objects.filter(fayda_id=mock_fayda_id).exists():
                # Create user with patient role
                user = User.objects.create(
                    fayda_id=mock_fayda_id,
                    username=f"fayda_{mock_fayda_id}",
                    first_name='Test',
                    last_name='User',
                    email=f'test.user.{mock_fayda_id[-4:]}@example.com',
                    fayda_verified=True,
                    fayda_verification_date=timezone.now()
                )
                
                # Assign patient role
                from users.models import UserRole
                UserRole.objects.create(
                    user=user,
                    role='patient',
                    is_primary=True,
                    is_active=True,
                    is_verified=True,
                    verified_date=timezone.now(),
                    assigned_reason="Fallback authentication registration"
                )
                
                # Generate eMedID for the user
                emed_id = EMedIDService.assign_emed_id_to_user(user)
                
                print(f"✅ Fallback authentication: User {mock_fayda_id} registered with patient role and eMedID {emed_id}")
            else:
                print(f"ℹ️ Fallback authentication: User {mock_fayda_id} already exists")
                
        except Exception as e:
            print(f"⚠️ Fallback authentication: Failed to register user {mock_fayda_id}: {str(e)}")
        
        return {
            'token_response': {
                'access_token': f'mock_access_token_{authorization_code[:10]}',
                'refresh_token': f'mock_refresh_token_{authorization_code[:10]}',
                'token_type': 'Bearer',
                'expires_in': 3600
            },
            'user_info': {
                'sub': mock_fayda_id,
                'fayda_id': mock_fayda_id,
                'given_name': 'Test',
                'family_name': 'User',
                'email': f'test.user.{mock_fayda_id[-4:]}@example.com',
                'name': f'Test User {mock_fayda_id[-4:]}',
                'preferred_username': f'user_{mock_fayda_id[-4:]}'
            }
        } 

class RoleManagementService:
    """Service for managing user roles and role assignments"""
    
    @staticmethod
    def get_role_route(role):
        """Map roles to their dashboard routes"""
        routes = {
            'patient': '/patient/dashboard',
            'doctor': '/dashboard/provider',
            'nurse': '/dashboard/provider',
            'admin': '/admin',
            'pharmacist': '/dashboard/provider',
        }
        return routes.get(role, '/patient/dashboard')
    
    @staticmethod
    def validate_role_combination(roles):
        """Validate role combinations"""
        if not roles:
            return False, "At least one role is required"
        
        # Everyone must be a patient
        if 'patient' not in roles:
            return False, "All users must have patient role"
        
        # Check for valid combinations
        valid_combinations = {
            'patient': ['doctor', 'nurse', 'admin', 'pharmacist'],
            'doctor': ['patient'],
            'nurse': ['patient'],
            'admin': ['patient'],
            'pharmacist': ['patient'],
        }
        
        for role in roles:
            if role != 'patient':
                if 'patient' not in roles:
                    return False, f"{role} must also be a patient"
        
        return True, "Valid role combination"
    
    @staticmethod
    def assign_roles_to_user(user, roles, assigned_by=None, reason=""):
        """Assign multiple roles to a user"""
        from .models import UserRole
        
        # Validate role combination
        is_valid, message = RoleManagementService.validate_role_combination(roles)
        if not is_valid:
            raise ValueError(f"Invalid role combination: {message}")
        
        # Remove existing roles that are not in the new list
        existing_roles = set(user.user_roles.filter(is_active=True).values_list('role', flat=True))
        roles_to_remove = existing_roles - set(roles)
        
        for role in roles_to_remove:
            user.user_roles.filter(role=role).update(is_active=False)
        
        # Add new roles
        created_roles = []
        for role in roles:
            user_role, created = UserRole.objects.get_or_create(
                user=user,
                role=role,
                defaults={
                    'is_active': True,
                    'assigned_by': assigned_by,
                    'assigned_reason': reason,
                    'is_verified': role == 'patient',  # Patient role auto-verified
                }
            )
            
            if not created:
                # Reactivate if it was deactivated
                user_role.is_active = True
                user_role.save()
            
            created_roles.append(user_role)
        
        # Set primary role (first role in list)
        if created_roles:
            primary_role = created_roles[0]
            primary_role.is_primary = True
            primary_role.save()
        
        return created_roles
    
    @staticmethod
    def get_user_roles_data(user):
        """Get formatted user roles data for API response"""
        roles = user.get_roles()
        
        return {
            'roles': [
                {
                    'id': role.role,
                    'title': str(role.get_role_display()),
                    'is_primary': role.is_primary,
                    'is_verified': role.is_verified,
                    'route': RoleManagementService.get_role_route(role.role),
                    'assigned_date': role.assigned_date.isoformat() if getattr(role, 'assigned_date', None) is not None else None,
                }
                for role in roles
            ],
            'has_multiple_roles': user.has_multiple_roles(),
            'primary_role': user.get_primary_role().role if user.get_primary_role() else None,
            'role_count': user.get_role_count(),
        } 

class RoleVerificationService:
    """Service for managing role verification requests and workflows"""
    
    # Role verification requirements
    ROLE_VERIFICATION_RULES = {
        'patient': {
            'requires_verification': False,
            'required_documents': [],
            'verification_time': '0 days',
            'auto_approve': True,
        },
        'doctor': {
            'requires_verification': True,
            'required_documents': ['medical_license', 'specialization_certificate'],
            'verification_time': '3-5 business days',
            'auto_approve': False,
        },
        'nurse': {
            'requires_verification': True,
            'required_documents': ['nursing_license', 'department_approval'],
            'verification_time': '2-3 business days',
            'auto_approve': False,
        },
        'admin': {
            'requires_verification': True,
            'required_documents': ['organization_approval', 'security_clearance'],
            'verification_time': '1-2 business days',
            'auto_approve': False,
        },
        'pharmacist': {
            'requires_verification': True,
            'required_documents': ['pharmacy_license', 'department_approval'],
            'verification_time': '2-3 business days',
            'auto_approve': False,
        },
    }
    
    @staticmethod
    def get_verification_requirements(role):
        """Get verification requirements for a specific role"""
        return RoleVerificationService.ROLE_VERIFICATION_RULES.get(role, {
            'requires_verification': True,
            'required_documents': [],
            'verification_time': '3-5 business days',
            'auto_approve': False,
        })
    
    @staticmethod
    def create_verification_request(user, requested_role, reason, additional_info=None):
        """Create a new role verification request"""
        from .models import RoleVerificationRequest, UserRole
        
        # Check if user already has this role
        if user.has_role(requested_role):
            raise ValueError(f"User already has the {requested_role} role")
        
        # Check if there's already a pending request for this role
        existing_request = RoleVerificationRequest.objects.filter(
            user=user,
            requested_role=requested_role,
            status=RoleVerificationRequest.Status.PENDING
        ).first()
        
        if existing_request:
            raise ValueError(f"User already has a pending request for {requested_role} role")
        
        # Get verification requirements
        requirements = RoleVerificationService.get_verification_requirements(requested_role)
        
        # Create verification request
        request = RoleVerificationRequest.objects.create(
            user=user,
            requested_role=requested_role,
            reason=reason,
            additional_info=additional_info or {}
        )
        
        # If role doesn't require verification, auto-approve
        if requirements['auto_approve']:
            RoleVerificationService.approve_request(request, user, "Auto-approved")
        
        return request
    
    @staticmethod
    def approve_request(verification_request, approved_by, admin_notes=""):
        """Approve a role verification request"""
        from .models import UserRole, RoleVerificationRequest
        
        if verification_request.status != RoleVerificationRequest.Status.PENDING:
            raise ValueError("Can only approve pending requests")
        
        # Update request status
        verification_request.status = RoleVerificationRequest.Status.APPROVED
        verification_request.reviewed_by = approved_by
        verification_request.review_date = timezone.now()
        verification_request.admin_notes = admin_notes
        verification_request.save()
        
        # Create or update user role
        user_role, created = UserRole.objects.get_or_create(
            user=verification_request.user,
            role=verification_request.requested_role,
            defaults={
                'is_active': True,
                'is_verified': True,
                'assigned_by': approved_by,
                'assigned_reason': f"Approved via verification request: {verification_request.reason}",
                'verified_by': approved_by,
                'verified_date': timezone.now(),
                'verification_notes': admin_notes,
            }
        )
        
        if not created:
            # Reactivate existing role
            user_role.is_active = True
            user_role.is_verified = True
            user_role.verified_by = approved_by
            user_role.verified_date = timezone.now()
            user_role.verification_notes = admin_notes
            user_role.save()
        
        return user_role
    
    @staticmethod
    def reject_request(verification_request, rejected_by, rejection_reason):
        """Reject a role verification request"""
        from .models import RoleVerificationRequest
        
        if verification_request.status != RoleVerificationRequest.Status.PENDING:
            raise ValueError("Can only reject pending requests")
        
        verification_request.status = RoleVerificationRequest.Status.REJECTED
        verification_request.reviewed_by = rejected_by
        verification_request.review_date = timezone.now()
        verification_request.rejection_reason = rejection_reason
        verification_request.save()
        
        return verification_request
    
    @staticmethod
    def cancel_request(verification_request, cancelled_by):
        """Cancel a role verification request"""
        from .models import RoleVerificationRequest
        
        if verification_request.status != RoleVerificationRequest.Status.PENDING:
            raise ValueError("Can only cancel pending requests")
        
        verification_request.status = RoleVerificationRequest.Status.CANCELLED
        verification_request.reviewed_by = cancelled_by
        verification_request.review_date = timezone.now()
        verification_request.save()
        
        return verification_request
    
    @staticmethod
    def get_user_verification_requests(user):
        """Get all verification requests for a user"""
        from .models import RoleVerificationRequest
        
        return RoleVerificationRequest.objects.filter(user=user).order_by('-created_at')
    
    @staticmethod
    def get_pending_verification_requests():
        """Get all pending verification requests for admin review"""
        from .models import RoleVerificationRequest
        
        return RoleVerificationRequest.objects.filter(
            status=RoleVerificationRequest.Status.PENDING
        ).order_by('-created_at')
    
    @staticmethod
    def validate_documents(verification_request, uploaded_documents):
        """Validate that all required documents are uploaded"""
        requirements = RoleVerificationService.get_verification_requirements(
            verification_request.requested_role
        )
        
        required_docs = set(requirements['required_documents'])
        uploaded_doc_types = set(doc.document_type for doc in uploaded_documents)
        
        missing_docs = required_docs - uploaded_doc_types
        
        return {
            'is_valid': len(missing_docs) == 0,
            'missing_documents': list(missing_docs),
            'uploaded_documents': list(uploaded_doc_types),
            'required_documents': list(required_docs),
        } 

class PermissionService:
    """Service for managing permissions and access control"""
    
    # Default permissions for each role
    DEFAULT_ROLE_PERMISSIONS = {
        'patient': {
            'patient_record': ['read', 'update'],
            'medical_record': ['read'],
            'appointment': ['read', 'create', 'update'],
            'prescription': ['read'],
            'emergency_plan': ['read'],
            'health_metric': ['read', 'create', 'update'],
            'symptom_log': ['read', 'create', 'update'],
        },
        'doctor': {
            'patient_record': ['read', 'update'],
            'medical_record': ['read', 'create', 'update'],
            'appointment': ['read', 'create', 'update', 'delete'],
            'prescription': ['read', 'create', 'update', 'delete'],
            'emergency_plan': ['read', 'create', 'update'],
            'health_metric': ['read', 'create', 'update'],
            'symptom_log': ['read', 'create', 'update'],
            'lab_result': ['read', 'create', 'update'],
            'visit_record': ['read', 'create', 'update'],
        },
        'nurse': {
            'patient_record': ['read', 'update'],
            'medical_record': ['read', 'create', 'update'],
            'appointment': ['read', 'create', 'update'],
            'prescription': ['read'],
            'emergency_plan': ['read', 'create', 'update'],
            'health_metric': ['read', 'create', 'update'],
            'symptom_log': ['read', 'create', 'update'],
            'lab_result': ['read', 'create'],
            'visit_record': ['read', 'create', 'update'],
        },
        'admin': {
            'patient_record': ['read', 'create', 'update', 'delete'],
            'medical_record': ['read', 'create', 'update', 'delete'],
            'appointment': ['read', 'create', 'update', 'delete'],
            'prescription': ['read', 'create', 'update', 'delete'],
            'emergency_plan': ['read', 'create', 'update', 'delete'],
            'health_metric': ['read', 'create', 'update', 'delete'],
            'symptom_log': ['read', 'create', 'update', 'delete'],
            'lab_result': ['read', 'create', 'update', 'delete'],
            'visit_record': ['read', 'create', 'update', 'delete'],
            'user_management': ['read', 'create', 'update', 'delete'],
            'role_management': ['read', 'create', 'update', 'delete'],
            'permission_management': ['read', 'create', 'update', 'delete'],
            'verification_request': ['read', 'approve', 'reject'],
            'audit_log': ['read', 'export'],
            'system_settings': ['read', 'update'],
        },
        'pharmacist': {
            'patient_record': ['read'],
            'prescription': ['read', 'create', 'update'],
            'medication': ['read', 'create', 'update'],
            'inventory': ['read', 'update'],
        },
    }
    
    @staticmethod
    def create_default_permissions():
        """Create default system permissions"""
        from .models import Permission
        
        permissions_data = [
            # Patient Management
            ('patient_record', 'Patient Record', 'Access to patient personal information', 'patient'),
            ('medical_record', 'Medical Record', 'Access to medical records and history', 'medical'),
            ('appointment', 'Appointment', 'Manage appointments and scheduling', 'appointment'),
            ('prescription', 'Prescription', 'Manage prescriptions and medications', 'prescription'),
            ('emergency_plan', 'Emergency Plan', 'Access to emergency care plans', 'emergency'),
            ('health_metric', 'Health Metric', 'Manage health measurements and vitals', 'medical'),
            ('symptom_log', 'Symptom Log', 'Record and track patient symptoms', 'medical'),
            ('lab_result', 'Lab Result', 'Manage laboratory test results', 'medical'),
            ('visit_record', 'Visit Record', 'Record patient visit information', 'medical'),
            
            # Administration
            ('user_management', 'User Management', 'Manage system users and accounts', 'admin'),
            ('role_management', 'Role Management', 'Manage user roles and assignments', 'admin'),
            ('permission_management', 'Permission Management', 'Manage system permissions', 'admin'),
            ('verification_request', 'Verification Request', 'Review role verification requests', 'verification'),
            ('audit_log', 'Audit Log', 'Access to system audit logs', 'audit'),
            ('system_settings', 'System Settings', 'Manage system configuration', 'admin'),
            
            # Pharmacy
            ('medication', 'Medication', 'Manage medication information', 'prescription'),
            ('inventory', 'Inventory', 'Manage medication inventory', 'prescription'),
        ]
        
        actions = ['create', 'read', 'update', 'delete', 'approve', 'reject', 'export', 'import']
        
        created_permissions = []
        for resource, name, description, category in permissions_data:
            for action in actions:
                code = f"{resource}_{action}"
                permission, created = Permission.objects.get_or_create(
                    code=code,
                    defaults={
                        'name': f"{name} - {action.title()}",
                        'description': f"{description} - {action} action",
                        'category': category,
                        'action': action,
                        'resource': resource,
                        'is_system': True,
                    }
                )
                if created:
                    created_permissions.append(permission)
        
        return created_permissions
    
    @staticmethod
    def assign_default_role_permissions():
        """Assign default permissions to roles"""
        from .models import Permission, RolePermission
        
        # Create permissions if they don't exist
        PermissionService.create_default_permissions()
        
        assigned_permissions = []
        
        for role, resources in PermissionService.DEFAULT_ROLE_PERMISSIONS.items():
            for resource, actions in resources.items():
                for action in actions:
                    permission_code = f"{resource}_{action}"
                    try:
                        permission = Permission.objects.get(code=permission_code)
                        role_permission, created = RolePermission.objects.get_or_create(
                            role=role,
                            permission=permission,
                            defaults={'is_active': True}
                        )
                        if created:
                            assigned_permissions.append(role_permission)
                    except Permission.DoesNotExist:
                        print(f"Permission {permission_code} not found")
        
        return assigned_permissions
    
    @staticmethod
    def assign_permission_to_role(role, permission_code, assigned_by=None, reason=""):
        """Assign a permission to a role"""
        from .models import Permission, RolePermission
        
        try:
            permission = Permission.objects.get(code=permission_code)
            role_permission, created = RolePermission.objects.get_or_create(
                role=role,
                permission=permission,
                defaults={
                    'is_active': True,
                    'assigned_by': assigned_by,
                    'assigned_reason': reason,
                }
            )
            
            if not created:
                role_permission.is_active = True
                role_permission.assigned_by = assigned_by
                role_permission.assigned_reason = reason
                role_permission.save()
            
            return role_permission
        except Permission.DoesNotExist:
            raise ValueError(f"Permission {permission_code} not found")
    
    @staticmethod
    def revoke_permission_from_role(role, permission_code, revoked_by=None, reason=""):
        """Revoke a permission from a role"""
        from .models import Permission, RolePermission
        
        try:
            permission = Permission.objects.get(code=permission_code)
            role_permission = RolePermission.objects.get(role=role, permission=permission)
            role_permission.is_active = False
            role_permission.assigned_reason = f"Revoked: {reason}"
            role_permission.save()
            return role_permission
        except (Permission.DoesNotExist, RolePermission.DoesNotExist):
            raise ValueError(f"Role permission not found for {role} - {permission_code}")
    
    @staticmethod
    def assign_permission_to_user(user, permission_code, is_granted=True, assigned_by=None, reason="", expiry_date=None):
        """Assign a permission to a user"""
        from .models import Permission, UserPermission
        
        try:
            permission = Permission.objects.get(code=permission_code)
            user_permission, created = UserPermission.objects.get_or_create(
                user=user,
                permission=permission,
                defaults={
                    'is_active': True,
                    'is_granted': is_granted,
                    'assigned_by': assigned_by,
                    'assigned_reason': reason,
                    'expiry_date': expiry_date,
                }
            )
            
            if not created:
                user_permission.is_active = True
                user_permission.is_granted = is_granted
                user_permission.assigned_by = assigned_by
                user_permission.assigned_reason = reason
                user_permission.expiry_date = expiry_date
                user_permission.save()
            
            return user_permission
        except Permission.DoesNotExist:
            raise ValueError(f"Permission {permission_code} not found")
    
    @staticmethod
    def revoke_permission_from_user(user, permission_code, revoked_by=None, reason=""):
        """Revoke a permission from a user"""
        from .models import Permission, UserPermission
        
        try:
            permission = Permission.objects.get(code=permission_code)
            user_permission = UserPermission.objects.get(user=user, permission=permission)
            user_permission.is_active = False
            user_permission.assigned_reason = f"Revoked: {reason}"
            user_permission.save()
            return user_permission
        except (Permission.DoesNotExist, UserPermission.DoesNotExist):
            raise ValueError(f"User permission not found for {user.username} - {permission_code}")
    
    @staticmethod
    def get_user_permissions_summary(user):
        """Get a summary of user permissions"""
        permissions = user.get_permissions()
        
        # Group by category
        categories = {}
        for perm_code in permissions:
            try:
                from .models import Permission
                permission = Permission.objects.get(code=perm_code)
                category = permission.category
                if category not in categories:
                    categories[category] = []
                categories[category].append({
                    'code': perm_code,
                    'name': permission.name,
                    'action': permission.action,
                    'resource': permission.resource,
                })
            except Permission.DoesNotExist:
                continue
        
        return {
            'total_permissions': len(permissions),
            'categories': categories,
            'permissions': permissions,
        }
    
    @staticmethod
    def check_resource_access(user, resource_type, resource_id=None, action='read'):
        """Check if user can access a specific resource"""
        return user.can_access_resource(resource_type, resource_id, action)
    
    @staticmethod
    def get_role_permissions(role):
        """Get all permissions for a specific role"""
        from .models import RolePermission
        
        role_permissions = RolePermission.objects.filter(role=role, is_active=True)
        return [rp.permission for rp in role_permissions]
    
    @staticmethod
    def get_user_permissions(user):
        """Get all permissions for a user (including role and individual)"""
        return user.get_permissions() 

class AuditService:
    """Service for comprehensive audit logging and compliance"""
    
    @staticmethod
    def log_action(user, action, severity='low', resource_type=None, resource_id=None, 
                   resource_name=None, description=None, request=None, response=None, metadata=None, **kwargs):
        """Alias for log_audit_event"""
        return AuditService.log_audit_event(
            user=user, action=action, severity=severity, resource_type=resource_type,
            resource_id=resource_id, resource_name=resource_name, description=description,
            request=request, response=response, metadata=metadata, **kwargs
        )

    @staticmethod
    def log_audit_event(user, action, severity='low', resource_type=None, resource_id=None, 
                       resource_name=None, description=None, request=None, response=None, metadata=None, **kwargs):
        """Log an audit event"""
        from .models import AuditLog
        
        # Sanitize request data
        request_data = {}
        if request:
            request_data = {
                'method': request.method,
                'path': request.path,
                'ip': AuditService._get_client_ip(request),
                'user_agent': request.META.get('HTTP_USER_AGENT', ''),
            }
            # Only include safe request data
            if hasattr(request, 'data') and isinstance(request.data, dict):
                request_data['data'] = AuditService._sanitize_data(request.data)
        
        # Sanitize response data
        response_data = {}
        if response:
            response_data = {
                'status': getattr(response, 'status_code', None),
                'data': AuditService._sanitize_data(getattr(response, 'data', {}))
            }
        
        # Create audit log entry
        audit_log = AuditLog.objects.create(
            user=user,
            action=action,
            severity=severity,
            resource_type=resource_type or '',
            resource_id=str(resource_id) if resource_id else '',
            resource_name=resource_name or '',
            description=description or '',
            ip_address=request_data.get('ip') or '',
            user_agent=request_data.get('user_agent') or '',
            request_method=request_data.get('method') or '',
            request_path=request_data.get('path') or '',
            request_data=request_data,
            response_status=response_data.get('status'),
            response_data=response_data,
            metadata=metadata or {}
        )
        
        return audit_log
    
    @staticmethod
    def log_data_access(user, access_type, data_type, patient_id=None, patient_name=None,
                       resource_id=None, resource_summary=None, purpose=None, clinical_justification=None,
                       request=None, session_id=None):
        """Log data access for HIPAA compliance"""
        from .models import DataAccessLog
        
        # Get client IP
        ip_address = '0.0.0.0'
        user_agent = ''
        if request:
            ip_address = AuditService._get_client_ip(request)
            user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Create data access log entry
        access_log = DataAccessLog.objects.create(
            user=user,
            access_type=access_type,
            data_type=data_type,
            patient_id=str(patient_id) if patient_id else '',
            patient_name=patient_name,
            resource_id=str(resource_id) if resource_id else '',
            resource_summary=resource_summary,
            purpose=purpose,
            clinical_justification=clinical_justification,
            ip_address=ip_address,
            user_agent=user_agent,
            session_id=session_id
        )
        
        return access_log
    
    @staticmethod
    def log_consent_activity(user, consent_type, consent_action, patient_id=None, patient_name=None,
                           consent_id=None, consent_version=None, consent_text=None, consent_document=None,
                           valid_from=None, valid_until=None, witnessed_by=None, witness_notes=None,
                           signature_method=None, request=None):
        """Log consent management activities"""
        from .models import ConsentLog
        
        # Get client IP
        ip_address = '0.0.0.0'
        user_agent = ''
        if request:
            ip_address = AuditService._get_client_ip(request)
            user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Create consent log entry
        consent_log = ConsentLog.objects.create(
            user=user,
            consent_type=consent_type,
            consent_action=consent_action,
            patient_id=str(patient_id) if patient_id else '',
            patient_name=patient_name,
            consent_id=consent_id,
            consent_version=consent_version,
            consent_text=consent_text,
            consent_document=consent_document,
            valid_from=valid_from,
            valid_until=valid_until,
            witnessed_by=witnessed_by,
            witness_notes=witness_notes,
            signature_method=signature_method,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        return consent_log
    
    @staticmethod
    def generate_compliance_report(report_type, title, description, period_start, period_end,
                                 generated_by=None, tags=None, metadata=None):
        """Generate a compliance report"""
        from .models import ComplianceReport
        
        # Create report
        report = ComplianceReport.objects.create(
            report_type=report_type,
            title=title,
            description=description,
            report_period_start=period_start,
            report_period_end=period_end,
            generated_by=generated_by,
            tags=tags or [],
            metadata=metadata or {}
        )
        
        # Generate report data based on type
        report_data = AuditService._generate_report_data(report)
        report.report_data = report_data
        report.status = 'generated'
        report.save()
        
        return report
    
    @staticmethod
    def _generate_report_data(report):
        """Generate report data based on report type"""
        from .models import AuditLog, DataAccessLog, ConsentLog
        
        if report.report_type == 'hipaa_audit':
            return AuditService._generate_hipaa_audit_data(report)
        elif report.report_type == 'access_review':
            return AuditService._generate_access_review_data(report)
        elif report.report_type == 'consent_review':
            return AuditService._generate_consent_review_data(report)
        elif report.report_type == 'security_audit':
            return AuditService._generate_security_audit_data(report)
        elif report.report_type == 'compliance_summary':
            return AuditService._generate_compliance_summary_data(report)
        
        return {}
    
    @staticmethod
    def _generate_hipaa_audit_data(report):
        """Generate HIPAA audit report data"""
        from .models import DataAccessLog, AuditLog
        
        # Get data access logs for the period
        access_logs = DataAccessLog.objects.filter(
            access_time__gte=report.report_period_start,
            access_time__lte=report.report_period_end
        )
        
        # Get security-related audit logs
        security_logs = AuditLog.objects.filter(
            timestamp__gte=report.report_period_start,
            timestamp__lte=report.report_period_end,
            action__in=['suspicious_activity', 'security_alert', 'access_denied', 'login', 'logout']
        )
        
        # Generate statistics
        total_accesses = access_logs.count()
        unique_users = access_logs.values('user').distinct().count()
        unique_patients = access_logs.values('patient_id').distinct().count()
        
        # Access by type
        access_by_type = {}
        for log in access_logs:
            access_type = log.access_type
            access_by_type[access_type] = access_by_type.get(access_type, 0) + 1
        
        # Access by data type
        access_by_data_type = {}
        for log in access_logs:
            data_type = log.data_type
            access_by_data_type[data_type] = access_by_data_type.get(data_type, 0) + 1
        
        # Security incidents
        security_incidents = security_logs.filter(severity__in=['high', 'critical']).count()
        
        return {
            'summary': {
                'total_accesses': total_accesses,
                'unique_users': unique_users,
                'unique_patients': unique_patients,
                'security_incidents': security_incidents,
            },
            'access_by_type': access_by_type,
            'access_by_data_type': access_by_data_type,
            'top_users': list(access_logs.values('user__username').annotate(
                count=models.Count('id')
            ).order_by('-count')[:10]),
            'top_patients': list(access_logs.values('patient_id', 'patient_name').annotate(
                count=models.Count('id')
            ).order_by('-count')[:10]),
            'security_events': list(security_logs.values('action', 'severity', 'timestamp', 'user__username')),
        }
    
    @staticmethod
    def _generate_access_review_data(report):
        """Generate access review report data"""
        from .models import DataAccessLog, User, UserRole
        
        # Get all users with their roles
        users_with_roles = User.objects.prefetch_related('user_roles').all()
        
        # Get access logs for the period
        access_logs = DataAccessLog.objects.filter(
            access_time__gte=report.report_period_start,
            access_time__lte=report.report_period_end
        )
        
        user_access_summary = []
        for user in users_with_roles:
            user_logs = access_logs.filter(user=user)
            user_access_summary.append({
                'user_id': user.id,
                'username': user.username,
                'email': user.email,
                'roles': [role.role for role in user.user_roles.filter(is_active=True)],
                'total_accesses': user_logs.count(),
                'unique_patients': user_logs.values('patient_id').distinct().count(),
                'last_access': user_logs.order_by('-access_time').first().access_time if user_logs.exists() else None,
            })
        
        return {
            'user_access_summary': user_access_summary,
            'inactive_users': [user for user in user_access_summary if user['total_accesses'] == 0],
            'high_activity_users': [user for user in user_access_summary if user['total_accesses'] > 100],
        }
    
    @staticmethod
    def _generate_consent_review_data(report):
        """Generate consent review report data"""
        from .models import ConsentLog
        
        # Get consent logs for the period
        consent_logs = ConsentLog.objects.filter(
            timestamp__gte=report.report_period_start,
            timestamp__lte=report.report_period_end
        )
        
        # Consent by type
        consent_by_type = {}
        for log in consent_logs:
            consent_type = log.consent_type
            consent_by_type[consent_type] = consent_by_type.get(consent_type, 0) + 1
        
        # Consent by action
        consent_by_action = {}
        for log in consent_logs:
            consent_action = log.consent_action
            consent_by_action[consent_action] = consent_by_action.get(consent_action, 0) + 1
        
        # Expired consents
        expired_consents = consent_logs.filter(
            valid_until__lt=timezone.now(),
            consent_action='granted'
        )
        
        return {
            'total_consents': consent_logs.count(),
            'consent_by_type': consent_by_type,
            'consent_by_action': consent_by_action,
            'expired_consents_count': expired_consents.count(),
            'recent_consents': list(consent_logs.order_by('-timestamp')[:20].values(
                'user__username', 'consent_type', 'consent_action', 'timestamp', 'patient_name'
            )),
        }
    
    @staticmethod
    def _generate_security_audit_data(report):
        """Generate security audit report data"""
        from .models import AuditLog, UserSession
        
        # Get security-related audit logs
        security_logs = AuditLog.objects.filter(
            timestamp__gte=report.report_period_start,
            timestamp__lte=report.report_period_end,
            action__in=['login', 'logout', 'suspicious_activity', 'security_alert', 'access_denied']
        )
        
        # Get user sessions
        sessions = UserSession.objects.filter(
            login_time__gte=report.report_period_start,
            login_time__lte=report.report_period_end
        )
        
        # Security statistics
        total_logins = security_logs.filter(action='login').count()
        total_logouts = security_logs.filter(action='logout').count()
        suspicious_activities = security_logs.filter(action='suspicious_activity').count()
        security_alerts = security_logs.filter(action='security_alert').count()
        access_denials = security_logs.filter(action='access_denied').count()
        
        # Failed login attempts
        failed_logins = security_logs.filter(
            action='login',
            response_status=401
        ).count()
        
        return {
            'summary': {
                'total_logins': total_logins,
                'total_logouts': total_logouts,
                'failed_logins': failed_logins,
                'suspicious_activities': suspicious_activities,
                'security_alerts': security_alerts,
                'access_denials': access_denials,
            },
            'security_events': list(security_logs.values(
                'action', 'severity', 'timestamp', 'user__username', 'ip_address', 'description'
            )),
            'active_sessions': sessions.filter(is_active=True).count(),
        }
    
    @staticmethod
    def _generate_compliance_summary_data(report):
        """Generate compliance summary report data"""
        from .models import AuditLog, DataAccessLog, ConsentLog, User, UserRole
        
        # Overall statistics
        total_users = User.objects.count()
        active_users = User.objects.filter(is_active=True).count()
        users_with_roles = UserRole.objects.filter(is_active=True).count()
        
        # Recent activity
        recent_audit_logs = AuditLog.objects.filter(
            timestamp__gte=report.report_period_start,
            timestamp__lte=report.report_period_end
        ).count()
        
        recent_data_access = DataAccessLog.objects.filter(
            access_time__gte=report.report_period_start,
            access_time__lte=report.report_period_end
        ).count()
        
        recent_consents = ConsentLog.objects.filter(
            timestamp__gte=report.report_period_start,
            timestamp__lte=report.report_period_end
        ).count()
        
        # Compliance status
        compliance_status = {
            'user_management': {
                'total_users': total_users,
                'active_users': active_users,
                'users_with_roles': users_with_roles,
                'verification_required': UserRole.objects.filter(is_verified=False).count(),
            },
            'data_access': {
                'total_accesses': recent_data_access,
                'unique_patients_accessed': DataAccessLog.objects.filter(
                    access_time__gte=report.report_period_start,
                    access_time__lte=report.report_period_end
                ).values('patient_id').distinct().count(),
            },
            'consent_management': {
                'total_consents': recent_consents,
                'active_consents': ConsentLog.objects.filter(
                    consent_action='granted',
                    valid_until__gt=timezone.now()
                ).count(),
                'expired_consents': ConsentLog.objects.filter(
                    consent_action='granted',
                    valid_until__lt=timezone.now()
                ).count(),
            },
            'security': {
                'total_audit_events': recent_audit_logs,
                'security_incidents': AuditLog.objects.filter(
                    timestamp__gte=report.report_period_start,
                    timestamp__lte=report.report_period_end,
                    severity__in=['high', 'critical']
                ).count(),
            }
        }
        
        return {
            'compliance_status': compliance_status,
            'period_summary': {
                'start_date': report.report_period_start,
                'end_date': report.report_period_end,
                'total_events': recent_audit_logs + recent_data_access + recent_consents,
            }
        }
    
    @staticmethod
    def _get_client_ip(request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    @staticmethod
    def _sanitize_data(data):
        """Sanitize sensitive data for audit logs"""
        if not isinstance(data, dict):
            return str(data)
        
        # Remove sensitive fields
        sensitive_fields = ['password', 'token', 'secret', 'key', 'authorization', 'cookie']
        sanitized = {}
        
        for key, value in data.items():
            if any(sensitive in key.lower() for sensitive in sensitive_fields):
                sanitized[key] = '[REDACTED]'
            elif isinstance(value, dict):
                sanitized[key] = AuditService._sanitize_data(value)
            elif isinstance(value, list):
                sanitized[key] = [AuditService._sanitize_data(item) if isinstance(item, dict) else item for item in value]
            else:
                sanitized[key] = value
        
        return sanitized
    
    @staticmethod
    def get_audit_summary(user=None, start_date=None, end_date=None, action=None, severity=None):
        """Get audit summary for reporting"""
        from .models import AuditLog
        
        queryset = AuditLog.objects.all()
        
        if user:
            queryset = queryset.filter(user=user)
        if start_date:
            queryset = queryset.filter(timestamp__gte=start_date)
        if end_date:
            queryset = queryset.filter(timestamp__lte=end_date)
        if action:
            queryset = queryset.filter(action=action)
        if severity:
            queryset = queryset.filter(severity=severity)
        
        return {
            'total_events': queryset.count(),
            'events_by_action': dict(queryset.values('action').annotate(count=models.Count('id')).values_list('action', 'count')),
            'events_by_severity': dict(queryset.values('severity').annotate(count=models.Count('id')).values_list('severity', 'count')),
            'events_by_user': dict(queryset.values('user__username').annotate(count=models.Count('id')).values_list('user__username', 'count')),
        }


class RegistrationService:
    """Unified service for handling different user registration workflows"""
    
    def __init__(self):
        # Import here to avoid circular import issues
        from django.contrib.auth import get_user_model
        from users.models import UserRole, RoleVerificationRequest, RoleVerificationDocument
        from healthcare.models import HealthcareFacility, FacilityStaff, Patient
        
        self.User = get_user_model()
        self.UserRole = UserRole
        self.RoleVerificationRequest = RoleVerificationRequest
        self.RoleVerificationDocument = RoleVerificationDocument
        self.HealthcareFacility = HealthcareFacility
        self.FacilityStaff = FacilityStaff
        self.Patient = Patient
        
        self.fayda_service = FaydaOIDCService()
        self.audit_service = AuditService()
    
    def _generate_temp_password(self, length=12):
        """Generate a temporary password for new users"""
        characters = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(secrets.choice(characters) for _ in range(length))
    
    def _verify_fayda_id(self, fayda_id):
        """Verify Fayda ID using existing OIDC service"""
        try:
            # Use existing Fayda service to verify ID
            # This would integrate with the actual Fayda API
            # For now, we'll simulate verification
            return True, {"verified": True, "user_info": {"name": "Test User"}}
        except Exception as e:
            return False, {"error": str(e)}
    
    @transaction.atomic
    def register_healthcare_provider(self, registration_data, admin_user=None):
        """
        Register a healthcare provider (Doctor, Nurse, Health Worker)
        
        Args:
            registration_data: {
                'fayda_id': str,
                'first_name': str,
                'last_name': str,
                'email': str,
                'phone_number': str,
                'role': 'doctor'|'nurse',
                'facility_id': int,
                'license_number': str (optional),
                'specialization': str (optional),
                'documents': list (optional)
            }
            admin_user: User who is performing the registration
        """
        try:
            # 1. Verify Fayda ID
            fayda_verified, fayda_info = self._verify_fayda_id(registration_data['fayda_id'])
            if not fayda_verified:
                raise ValidationError("Fayda ID verification failed")
            
            # 2. Create or get user
            user, created = self.User.objects.get_or_create(
                fayda_id=registration_data['fayda_id'],
                defaults={
                    'first_name': registration_data['first_name'],
                    'last_name': registration_data['last_name'],
                    'email': registration_data['email'],
                    'phone_number': registration_data['phone_number'],
                    'fayda_verified': True,
                    'fayda_verification_date': timezone.now(),
                    'username': registration_data['fayda_id'],  # Use Fayda ID as username
                    'password': self._generate_temp_password()
                }
            )
            
            # 3. Assign role
            user_role, role_created = self.UserRole.objects.get_or_create(
                user=user,
                role=registration_data['role'],
                defaults={
                    'is_primary': True,
                    'is_active': True,
                    'assigned_by': admin_user,
                    'assigned_reason': f"Registered as healthcare provider by {admin_user.get_full_name() if admin_user else 'System'}"
                }
            )
            
            # 4. Link to facility
            facility = self.HealthcareFacility.objects.get(id=registration_data['facility_id'])
            facility_staff, staff_created = self.FacilityStaff.objects.get_or_create(
                user=user,
                facility=facility,
                role=registration_data['role'],
                defaults={
                    'staff_id': f"{facility.facility_id}_{user.fayda_id}",
                    'is_primary_facility': True,
                    'is_active': True,
                    'license_number': registration_data.get('license_number', ''),
                    'specialization': registration_data.get('specialization', ''),
                    'assigned_by': admin_user,
                    'assignment_reason': f"Registered as {registration_data['role']} at {facility.name}"
                }
            )
            
            # 5. Create verification request (optional documents)
            if registration_data.get('documents'):
                verification_request = self.RoleVerificationRequest.objects.create(
                    user=user,
                    requested_role=registration_data['role'],
                    request_type='new_role',
                    status='pending',
                    reason=f"Professional registration for {registration_data['role']} role",
                    additional_info={
                        'facility_id': facility.id,
                        'facility_name': facility.name,
                        'license_number': registration_data.get('license_number'),
                        'specialization': registration_data.get('specialization')
                    }
                )
                
                # Upload documents (optional)
                for doc_data in registration_data.get('documents', []):
                    self.RoleVerificationDocument.objects.create(
                        verification_request=verification_request,
                        document_type=doc_data.get('type', 'other'),
                        document_name=doc_data.get('name', 'Document'),
                        document_file=doc_data.get('file'),
                        file_size=doc_data.get('size', 0),
                        file_type=doc_data.get('mime_type', 'application/octet-stream')
                    )
            else:
                # Auto-approve if no documents required
                user_role.is_verified = True
                user_role.verified_by = admin_user
                user_role.verified_date = timezone.now()
                user_role.save()
                
                facility_staff.verification_status = 'verified'
                facility_staff.verified_by = admin_user
                facility_staff.verification_date = timezone.now()
                facility_staff.save()
            
            # 6. Audit logging
            # Create a mock request object for audit logging
            class MockRequest:
                def __init__(self):
                    self.META = {'HTTP_USER_AGENT': 'eMedID-RegistrationService/1.0'}
                    self.method = 'POST'
                    self.path = '/api/users/fayda-callback/'
                    self.data = {}
            
            mock_request = MockRequest()
            
            AuditService.log_audit_event(
                user=admin_user,
                action='healthcare_provider_registration',
                resource_type='user',
                resource_id=user.id,
                description=f"Registered {registration_data['role']} {user.get_full_name()} at {facility.name}",
                severity='medium',
                request=mock_request
            )
            
            return {
                'success': True,
                'user_id': user.id,
                'user_role_id': user_role.id,
                'facility_staff_id': facility_staff.id,
                'temp_password': user.password if created else None,
                'verification_required': bool(registration_data.get('documents'))
            }
            
        except Exception as e:
            raise ValidationError(f"Registration failed: {str(e)}")
    
    @transaction.atomic
    def register_pharmacist(self, registration_data, admin_user=None):
        """
        Register a pharmacist
        
        Args:
            registration_data: {
                'fayda_id': str,
                'first_name': str,
                'last_name': str,
                'email': str,
                'phone_number': str,
                'pharmacy_id': int,
                'license_number': str (optional),
                'documents': list (optional)
            }
        """
        try:
            # 1. Verify Fayda ID
            fayda_verified, fayda_info = self._verify_fayda_id(registration_data['fayda_id'])
            if not fayda_verified:
                raise ValidationError("Fayda ID verification failed")
            
            # 2. Create or get user
            user, created = self.User.objects.get_or_create(
                fayda_id=registration_data['fayda_id'],
                defaults={
                    'first_name': registration_data['first_name'],
                    'last_name': registration_data['last_name'],
                    'email': registration_data['email'],
                    'phone_number': registration_data['phone_number'],
                    'fayda_verified': True,
                    'fayda_verification_date': timezone.now(),
                    'username': registration_data['fayda_id'],
                    'password': self._generate_temp_password()
                }
            )
            
            # 3. Assign pharmacist role
            user_role, role_created = self.UserRole.objects.get_or_create(
                user=user,
                role='pharmacist',
                defaults={
                    'is_primary': True,
                    'is_active': True,
                    'assigned_by': admin_user,
                    'assigned_reason': f"Registered as pharmacist by {admin_user.get_full_name() if admin_user else 'System'}"
                }
            )
            
            # 4. Link to pharmacy facility
            pharmacy = HealthcareFacility.objects.get(
                id=registration_data['pharmacy_id'],
                facility_type='pharmacy'
            )
            facility_staff, staff_created = FacilityStaff.objects.get_or_create(
                user=user,
                facility=pharmacy,
                role='pharmacist',
                defaults={
                    'staff_id': f"{pharmacy.facility_id}_{user.fayda_id}",
                    'is_primary_facility': True,
                    'is_active': True,
                    'license_number': registration_data.get('license_number', ''),
                    'assigned_by': admin_user,
                    'assignment_reason': f"Registered as pharmacist at {pharmacy.name}"
                }
            )
            
            # 5. Handle documents (optional)
            if registration_data.get('documents'):
                verification_request = RoleVerificationRequest.objects.create(
                    user=user,
                    requested_role='pharmacist',
                    request_type='new_role',
                    status='pending',
                    reason="Pharmacist registration with documents",
                    additional_info={
                        'pharmacy_id': pharmacy.id,
                        'pharmacy_name': pharmacy.name,
                        'license_number': registration_data.get('license_number')
                    }
                )
                
                for doc_data in registration_data.get('documents', []):
                    RoleVerificationDocument.objects.create(
                        verification_request=verification_request,
                        document_type=doc_data.get('type', 'other'),
                        document_name=doc_data.get('name', 'Document'),
                        document_file=doc_data.get('file'),
                        file_size=doc_data.get('size', 0),
                        file_type=doc_data.get('mime_type', 'application/octet-stream')
                    )
            else:
                # Auto-approve if no documents
                user_role.is_verified = True
                user_role.verified_by = admin_user
                user_role.verified_date = timezone.now()
                user_role.save()
                
                facility_staff.verification_status = 'verified'
                facility_staff.verified_by = admin_user
                facility_staff.verification_date = timezone.now()
                facility_staff.save()
            
            # 6. Audit logging
            # Create a mock request object for audit logging
            class MockRequest:
                def __init__(self):
                    self.META = {'HTTP_USER_AGENT': 'eMedID-RegistrationService/1.0'}
                    self.method = 'POST'
                    self.path = '/api/users/fayda-callback/'
                    self.data = {}
            
            mock_request = MockRequest()
            
            AuditService.log_audit_event(
                user=admin_user,
                action='pharmacist_registration',
                resource_type='user',
                resource_id=user.id,
                description=f"Registered pharmacist {user.get_full_name()} at {pharmacy.name}",
                severity='medium',
                request=mock_request
            )
            
            return {
                'success': True,
                'user_id': user.id,
                'user_role_id': user_role.id,
                'facility_staff_id': facility_staff.id,
                'temp_password': user.password if created else None,
                'verification_required': bool(registration_data.get('documents'))
            }
            
        except Exception as e:
            raise ValidationError(f"Pharmacist registration failed: {str(e)}")
    
    @transaction.atomic
    def register_patient(self, fayda_id, consent_data=None):
        """
        Register a patient (automatic or self-registration)
        
        Args:
            fayda_id: str
            consent_data: dict (optional) - consent preferences
        """
        try:
            # 1. Verify Fayda ID
            fayda_verified, fayda_info = self._verify_fayda_id(fayda_id)
            if not fayda_verified:
                raise ValidationError("Fayda ID verification failed")
            
            # 2. Create or get user
            user, created = self.User.objects.get_or_create(
                fayda_id=fayda_id,
                defaults={
                    'first_name': fayda_info.get('user_info', {}).get('name', 'Unknown'),
                    'last_name': '',
                    'username': fayda_id,
                    'fayda_verified': True,
                    'fayda_verification_date': timezone.now(),
                    'data_consent': consent_data.get('data_consent', False) if consent_data else False,
                    'consent_date': timezone.now() if consent_data and consent_data.get('data_consent') else None
                }
            )
            
            if not created:
                # If user already exists, ensure pin_hash and pin_set_at are not overwritten
                # These fields are handled by PINAuthenticationService and should persist across logins
                pass # No explicit action needed here as get_or_create doesn't overwrite existing fields unless specified in defaults
            
            # 3. Assign patient role
            user_role, role_created = self.UserRole.objects.get_or_create(
                user=user,
                role='patient',
                defaults={
                    'is_primary': True,
                    'is_active': True,
                    'is_verified': True,  # Patients are auto-verified
                    'verified_date': timezone.now(),
                    'assigned_reason': "Automatic patient registration via Fayda"
                }
            )
            
            # 4. Create patient profile
            patient_profile, profile_created = self.Patient.objects.get_or_create(
                user=user,
                defaults={
                    'data_sharing_consent': consent_data.get('data_sharing_consent', False) if consent_data else False,
                    'emergency_access_consent': consent_data.get('emergency_access_consent', True) if consent_data else True
                }
            )
            
            # 5. Audit logging
            # Create a mock request object for audit logging
            class MockRequest:
                def __init__(self):
                    self.META = {'HTTP_USER_AGENT': 'eMedID-RegistrationService/1.0'}
                    self.method = 'POST'
                    self.path = '/api/users/fayda-callback/'
                    self.data = {}
            
            mock_request = MockRequest()
            
            AuditService.log_audit_event(
                user=user,
                action='patient_registration',
                resource_type='user',
                resource_id=user.id,
                description=f"Patient {user.get_full_name()} registered via Fayda",
                severity='low',
                request=mock_request
            )
            
            return {
                'success': True,
                'user_id': user.id,
                'user_role_id': user_role.id,
                'patient_profile_id': patient_profile.id,
                'is_new_registration': created
            }
            
        except Exception as e:
            raise ValidationError(f"Patient registration failed: {str(e)}")
    
    @transaction.atomic
    def register_system_admin(self, registration_data, super_admin_user=None):
        """
        Register a system admin or regional health manager
        
        Args:
            registration_data: {
                'fayda_id': str,
                'first_name': str,
                'last_name': str,
                'email': str,
                'phone_number': str,
                'admin_level': 'system_admin'|'regional_manager',
                'region': str (optional),
                'credentials': dict (optional)
            }
        """
        try:
            # 1. Verify Fayda ID
            fayda_verified, fayda_info = self._verify_fayda_id(registration_data['fayda_id'])
            if not fayda_verified:
                raise ValidationError("Fayda ID verification failed")
            
            # 2. Create or get user
            user, created = self.User.objects.get_or_create(
                fayda_id=registration_data['fayda_id'],
                defaults={
                    'first_name': registration_data['first_name'],
                    'last_name': registration_data['last_name'],
                    'email': registration_data['email'],
                    'phone_number': registration_data['phone_number'],
                    'fayda_verified': True,
                    'fayda_verification_date': timezone.now(),
                    'username': registration_data['fayda_id'],
                    'password': self._generate_temp_password()
                }
            )
            
            # 3. Assign admin role
            user_role, role_created = self.UserRole.objects.get_or_create(
                user=user,
                role='admin',
                defaults={
                    'is_primary': True,
                    'is_active': True,
                    'assigned_by': super_admin_user,
                    'assigned_reason': f"Registered as {registration_data['admin_level']} by {super_admin_user.get_full_name() if super_admin_user else 'System'}"
                }
            )
            
            # 4. Handle credentials (optional)
            if registration_data.get('credentials'):
                verification_request = RoleVerificationRequest.objects.create(
                    user=user,
                    requested_role='admin',
                    request_type='new_role',
                    status='pending',
                    reason=f"{registration_data['admin_level']} registration with credentials",
                    additional_info={
                        'admin_level': registration_data['admin_level'],
                        'region': registration_data.get('region'),
                        'credentials': registration_data.get('credentials')
                    }
                )
                
                # Upload credential documents (optional)
                for doc_data in registration_data.get('credentials', {}).get('documents', []):
                    RoleVerificationDocument.objects.create(
                        verification_request=verification_request,
                        document_type=doc_data.get('type', 'other'),
                        document_name=doc_data.get('name', 'Credential Document'),
                        document_file=doc_data.get('file'),
                        file_size=doc_data.get('size', 0),
                        file_type=doc_data.get('mime_type', 'application/octet-stream')
                    )
            else:
                # Auto-approve if no credentials required
                user_role.is_verified = True
                user_role.verified_by = super_admin_user
                user_role.verified_date = timezone.now()
                user_role.save()
            
            # 5. Audit logging
            # Create a mock request object for audit logging
            class MockRequest:
                def __init__(self):
                    self.META = {'HTTP_USER_AGENT': 'eMedID-RegistrationService/1.0'}
                    self.method = 'POST'
                    self.path = '/api/users/fayda-callback/'
                    self.data = {}
            
            mock_request = MockRequest()
            
            AuditService.log_audit_event(
                user=super_admin_user,
                action='admin_registration',
                resource_type='user',
                resource_id=user.id,
                description=f"Registered {registration_data['admin_level']} {user.get_full_name()}",
                severity='high',
                request=mock_request
            )
            
            return {
                'success': True,
                'user_id': user.id,
                'user_role_id': user_role.id,
                'temp_password': user.password if created else None,
                'verification_required': bool(registration_data.get('credentials'))
            }
            
        except Exception as e:
            raise ValidationError(f"Admin registration failed: {str(e)}")
    
    def get_registration_status(self, fayda_id):
        """Get registration status for a Fayda ID"""
        try:
            user = self.User.objects.get(fayda_id=fayda_id)
            roles = user.get_roles()
            
            return {
                'user_exists': True,
                'fayda_verified': user.fayda_verified,
                'roles': [{'role': role.role, 'verified': role.is_verified} for role in roles],
                'primary_role': user.get_primary_role().role if user.get_primary_role() else None
            }
        except self.User.DoesNotExist:
            return {
                'user_exists': False,
                'fayda_verified': False,
                'roles': [],
                'primary_role': None
            } 

# NEW AUTHENTICATION SERVICES

class EMedIDService:
    """Service for managing eMedID (Public Health ID) generation and management"""
    
    @staticmethod
    def generate_emed_id():
        """Generate a unique eMedID (e.g., EMD-8723)"""
        import random
        import string
        
        # Generate 4-digit number
        number = random.randint(1000, 9999)
        
        # Check if already exists
        emed_id = f"EMD-{number}"
        from django.contrib.auth import get_user_model
        User = get_user_model()
        while User.objects.filter(emed_id=emed_id).exists():
            number = random.randint(1000, 9999)
            emed_id = f"EMD-{number}"
        
        return emed_id
    
    @staticmethod
    def assign_emed_id_to_user(user):
        """Assign eMedID to a user"""
        from django.utils import timezone
        
        if user.emed_id:
            raise ValidationError("User already has an eMedID")
        
        emed_id = EMedIDService.generate_emed_id()
        user.emed_id = emed_id
        user.emed_id_generated_at = timezone.now()
        user.emed_id_status = 'active'
        user.save()
        
        return emed_id
    
    @staticmethod
    def validate_emed_id(emed_id):
        """Validate eMedID format"""
        import re
        pattern = r'^EMD-\d{4}$'
        if not re.match(pattern, emed_id):
            raise ValidationError("Invalid eMedID format. Expected format: EMD-XXXX")
        return True
    
    @staticmethod
    def get_user_by_emed_id(emed_id):
        """Get user by eMedID"""
        try:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            return User.objects.get(emed_id=emed_id, emed_id_status='active')
        except User.DoesNotExist:
            return None

class PINAuthenticationService:
    """Service for PIN-based authentication"""

    @staticmethod
    def set_pin(user, pin):
        """Set hashed PIN for user"""
        from django.utils import timezone
        user.pin_hash = PINAuthenticationService.hash_pin(pin)
        user.pin_set_at = timezone.now()
        user.save()
        return True
    
    @staticmethod
    def hash_pin(pin):
        """Hash a 6-digit PIN"""
        import hashlib
        import os
        
        if not pin or len(pin) != 6 or not pin.isdigit():
            raise ValidationError("PIN must be exactly 6 digits")
        
        # Add salt and hash
        salt = os.urandom(32)
        hash_obj = hashlib.pbkdf2_hmac('sha256', pin.encode(), salt, 100000)
        return salt.hex() + hash_obj.hex()
    
    @staticmethod
    def verify_pin(user, pin):
        """Verify user's PIN"""
        import hashlib
        
        if not user.pin_hash:
            return False
        
        # Extract salt and hash
        salt_hex = user.pin_hash[:64]
        stored_hash = user.pin_hash[64:]
        
        # Hash the provided PIN with the same salt
        salt = bytes.fromhex(salt_hex)
        hash_obj = hashlib.pbkdf2_hmac('sha256', pin.encode(), salt, 100000)
        provided_hash = hash_obj.hex()
        
        return provided_hash == stored_hash
    
    @staticmethod
    def set_user_pin(user, pin):
        """Set PIN for user"""
        from django.utils import timezone
        
        pin_hash = PINAuthenticationService.hash_pin(pin)
        user.pin_hash = pin_hash
        user.pin_set_at = timezone.now()
        user.pin_attempts = 0
        user.pin_locked_until = None
        user.save()
    
    @staticmethod
    def authenticate_with_pin(emed_id, pin):
        """Authenticate user with eMedID and PIN"""
        from django.utils import timezone
        
        # Get user by eMedID
        user = EMedIDService.get_user_by_emed_id(emed_id)
        if not user:
            return None
        
        # Check if PIN is locked
        if user.pin_locked_until and timezone.now() < user.pin_locked_until:
            raise ValidationError("PIN is temporarily locked. Try again later.")
        
        # Verify PIN
        if PINAuthenticationService.verify_pin(user, pin):
            # Reset failed attempts
            user.pin_attempts = 0
            user.pin_locked_until = None
            user.save()
            return user
        else:
            # Increment failed attempts
            user.pin_attempts += 1
            
            # Lock PIN after 5 failed attempts for 30 minutes
            if user.pin_attempts >= 5:
                user.pin_locked_until = timezone.now() + timedelta(minutes=30)
            
            user.save()
            return None

class TokenAccessService:
    """Service for managing access tokens and consent-based access"""
    
    @staticmethod
    def generate_access_token():
        """Generate unique access token"""
        import secrets
        import string
        
        # Generate 32-character alphanumeric token
        alphabet = string.ascii_letters + string.digits
        token = ''.join(secrets.choice(alphabet) for _ in range(32))
        
        # Check if already exists
        while AccessToken.objects.filter(token_id=token).exists():
            token = ''.join(secrets.choice(alphabet) for _ in range(32))
        
        return token
    
    @staticmethod
    def create_consent_token(patient, granted_by, granted_to=None, facility=None, 
                           access_scope=None, purpose="", duration_hours=24):
        """Create a consent-based access token"""
        from django.utils import timezone
        
        token_id = TokenAccessService.generate_access_token()
        expires_at = timezone.now() + timedelta(hours=duration_hours)
        
        token = AccessToken.objects.create(
            token_id=token_id,
            token_type=AccessToken.TokenType.CONSENT_GRANT,
            patient=patient,
            granted_by=granted_by,
            granted_to=granted_to,
            facility=facility,
            access_scope=access_scope or {},
            purpose=purpose,
            expires_at=expires_at
        )
        
        return token
    
    @staticmethod
    def create_emergency_token(patient, accessed_by, facility=None, emergency_type="", 
                             clinical_justification="", duration_minutes=30):
        """Create emergency access token"""
        from django.utils import timezone
        
        token_id = TokenAccessService.generate_access_token()
        expires_at = timezone.now() + timedelta(minutes=duration_minutes)
        
        token = AccessToken.objects.create(
            token_id=token_id,
            token_type=AccessToken.TokenType.EMERGENCY_ACCESS,
            patient=patient,
            granted_by=accessed_by,
            facility=facility,
            purpose=f"Emergency access: {emergency_type}",
            clinical_justification=clinical_justification,
            expires_at=expires_at
        )
        
        return token
    
    @staticmethod
    def validate_access_token(token_id, user=None, facility=None):
        """Validate access token and return associated data"""
        try:
            token = AccessToken.objects.get(token_id=token_id)
            
            if not token.is_valid():
                return None
            
            # Check if token is for specific user/facility
            if user and token.granted_to and token.granted_to != user:
                return None
            
            if facility and token.facility and token.facility != facility:
                return None
            
            return token
        except AccessToken.DoesNotExist:
            return None
    
    @staticmethod
    def use_access_token(token_id, user=None, ip_address=None):
        """Use an access token and log the access"""
        token = TokenAccessService.validate_access_token(token_id, user)
        if not token:
            return False
        
        # Mark token as used
        token.use_token(user, ip_address)
        
        # Log the access
        AuditService.log_data_access(
            user=user or token.granted_by,
            access_type='view',
            data_type='patient_record',
            patient_id=token.patient.fayda_id,
            patient_name=f"{token.patient.first_name} {token.patient.last_name}",
            resource_id=token.token_id,
            resource_summary=f"Access via {token.get_token_type_display()} token",
            purpose=token.purpose,
            clinical_justification=token.clinical_justification
        )
        
        return True

class QRCodeService:
    """Service for QR code generation and management"""
    
    @staticmethod
    def generate_qr_code(patient, qr_type, access_token, duration_hours=24):
        """Generate QR code for patient data access"""
        from django.utils import timezone
        import uuid
        
        qr_id = str(uuid.uuid4())
        expires_at = timezone.now() + timedelta(hours=duration_hours)
        
        # Generate QR data (URL or encoded data)
        qr_data = f"https://emedid.et/access/{qr_id}"
        
        qr_code = QRCodeAccess.objects.create(
            qr_id=qr_id,
            qr_type=qr_type,
            patient=patient,
            access_token=access_token,
            qr_data=qr_data,
            expires_at=expires_at
        )
        
        return qr_code
    
    @staticmethod
    def scan_qr_code(qr_id, scanned_by):
        """Process QR code scan"""
        try:
            qr_code = QRCodeAccess.objects.get(qr_id=qr_id)
            
            if not qr_code.is_valid():
                return None
            
            # Record the scan
            qr_code.scan_qr(scanned_by)
            
            # Use the associated access token
            TokenAccessService.use_access_token(
                qr_code.access_token.token_id, 
                scanned_by
            )
            
            return qr_code
        except QRCodeAccess.DoesNotExist:
            return None

class OfflineAccessService:
    """Service for offline access management"""
    
    @staticmethod
    def create_offline_token(health_worker, facility, offline_scope, 
                           allowed_patients=None, allowed_actions=None, duration_days=7):
        """Create offline access token for health worker"""
        from django.utils import timezone
        import uuid
        
        token_id = str(uuid.uuid4())
        expires_at = timezone.now() + timedelta(days=duration_days)
        
        token = OfflineAccessToken.objects.create(
            token_id=token_id,
            health_worker=health_worker,
            facility=facility,
            offline_scope=offline_scope,
            allowed_patients=allowed_patients or [],
            allowed_actions=allowed_actions or ['read'],
            expires_at=expires_at
        )
        
        return token
    
    @staticmethod
    def validate_offline_token(token_id, health_worker, facility):
        """Validate offline access token"""
        try:
            token = OfflineAccessToken.objects.get(
                token_id=token_id,
                health_worker=health_worker,
                facility=facility
            )
            
            return token if token.is_valid() else None
        except OfflineAccessToken.DoesNotExist:
            return None
    
    @staticmethod
    def sync_offline_changes(token_id, changes):
        """Sync offline changes back to main system"""
        try:
            token = OfflineAccessToken.objects.get(token_id=token_id)
            
            # Add changes to pending sync
            token.pending_changes.extend(changes)
            token.sync_status = 'pending'
            token.save()
            
            # Process changes (implement sync logic here)
            # This would typically involve:
            # 1. Validating changes
            # 2. Applying changes to main database
            # 3. Resolving conflicts
            # 4. Updating sync status
            
            return True
        except OfflineAccessToken.DoesNotExist:
            return False

class EmergencyAccessService:
    """Service for emergency access management"""
    
    @staticmethod
    def create_emergency_access(patient, accessed_by, emergency_type, 
                              emergency_description, clinical_justification, 
                              facility=None, data_types=None):
        """Create emergency access session"""
        from django.utils import timezone
        
        # Create emergency access token
        token = TokenAccessService.create_emergency_token(
            patient=patient,
            accessed_by=accessed_by,
            facility=facility,
            emergency_type=emergency_type,
            clinical_justification=clinical_justification,
            duration_minutes=30
        )
        
        # Log emergency access
        emergency_log = EmergencyAccessLog.objects.create(
            patient=patient,
            accessed_by=accessed_by,
            facility=facility,
            emergency_type=emergency_type,
            emergency_description=emergency_description,
            clinical_justification=clinical_justification,
            access_token=token,
            data_accessed=data_types or ['emergency_info', 'medical_summary'],
            ip_address=EmergencyAccessService._get_client_ip(),
            user_agent=EmergencyAccessService._get_user_agent()
        )
        
        return {
            'token': token,
            'emergency_log': emergency_log
        }
    
    @staticmethod
    def end_emergency_access(emergency_log_id):
        """End emergency access session"""
        try:
            emergency_log = EmergencyAccessLog.objects.get(id=emergency_log_id)
            emergency_log.end_access()
            
            # Revoke associated token
            if emergency_log.access_token:
                emergency_log.access_token.revoke_token(
                    reason="Emergency access ended"
                )
            
            return True
        except EmergencyAccessLog.DoesNotExist:
            return False
    
    @staticmethod
    def _get_client_ip():
        """Get client IP address (placeholder)"""
        return "127.0.0.1"
    
    @staticmethod
    def _get_user_agent():
        """Get user agent (placeholder)"""
        return "Emergency Access Service" 