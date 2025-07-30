import jwt
import requests
import json
import base64
from datetime import datetime, timedelta
from django.conf import settings
from django.utils import timezone
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateNumbers, RSAPublicNumbers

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
        """Create RSA private key from JWK"""
        try:
            # First, try to decode base64 if the private key is base64-encoded
            try:
                # Check if it's base64-encoded by trying to decode it
                decoded_key = base64.b64decode(self.private_key)
                private_key_data = json.loads(decoded_key.decode('utf-8'))
            except (base64.binascii.Error, UnicodeDecodeError, json.JSONDecodeError):
                # If base64 decoding fails, try to parse as direct JSON
                private_key_data = json.loads(self.private_key)
            
            # Decode the components
            n = int.from_bytes(self._decode_base64_url_safe(private_key_data['n']), 'big')
            e = int.from_bytes(self._decode_base64_url_safe(private_key_data['e']), 'big')
            d = int.from_bytes(self._decode_base64_url_safe(private_key_data['d']), 'big')
            p = int.from_bytes(self._decode_base64_url_safe(private_key_data['p']), 'big')
            q = int.from_bytes(self._decode_base64_url_safe(private_key_data['q']), 'big')
            dp = int.from_bytes(self._decode_base64_url_safe(private_key_data['dp']), 'big')
            dq = int.from_bytes(self._decode_base64_url_safe(private_key_data['dq']), 'big')
            qi = int.from_bytes(self._decode_base64_url_safe(private_key_data['qi']), 'big')
            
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
            
            return private_numbers.private_key()
        except Exception as e:
            raise Exception(f"Failed to create private key: {str(e)}")
        
    def generate_client_assertion(self):
        """Generate JWT client assertion for OAuth"""
        try:
            now = datetime.utcnow()
            payload = {
                'iss': self.client_id,
                'sub': self.client_id,
                'aud': self.token_endpoint,
                'iat': int(now.timestamp()),
                'exp': int((now + timedelta(minutes=self.expiration_time)).timestamp()),
                'jti': f"{now.timestamp()}"
            }
            
            private_key = self._create_private_key()
            return jwt.encode(payload, private_key, algorithm=self.algorithm)
        except Exception as e:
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
            
            response = requests.post(self.token_endpoint, data=data, headers=headers)
            
            if response.status_code != 200:
                raise Exception(f"Token exchange failed: {response.status_code} - {response.text}")
                
            return response.json()
        except Exception as e:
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
        """Verify if Fayda ID exists and is valid"""
        # This would typically call Fayda's verification API
        # For now, we'll use the test IDs provided
        test_ids = [
            settings.FAYDA_TEST_ID_1,
            settings.FAYDA_TEST_ID_2
        ]
        return fayda_id in test_ids
    
    def authenticate_user(self, authorization_code, state=None):
        """Complete OIDC authentication flow"""
        try:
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
            raise Exception(f"Authentication failed: {str(e)}") 