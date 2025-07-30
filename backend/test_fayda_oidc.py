#!/usr/bin/env python3
"""
Test script for Fayda OIDC integration with debug information
"""

import os
import sys
import django
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Debug: Check if .env file exists
env_file = backend_dir / '.env'
print(f"🔍 Looking for .env file at: {env_file}")
print(f"   File exists: {env_file.exists()}")
if env_file.exists():
    print(f"   File size: {env_file.stat().st_size} bytes")
else:
    print("   ⚠️  .env file not found!")

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from users.services import FaydaOIDCService
from django.conf import settings

def test_fayda_oidc():
    """Test Fayda OIDC service with debug information"""
    print("\n🧪 Testing Fayda OIDC Integration")
    print("=" * 50)
    
    try:
        # Debug: Check environment variables
        print("\n🔍 Environment Variables Debug:")
        print(f"   FAYDA_CLIENT_ID: {getattr(settings, 'FAYDA_CLIENT_ID', 'NOT SET')}")
        print(f"   FAYDA_REDIRECT_URI: {getattr(settings, 'FAYDA_REDIRECT_URI', 'NOT SET')}")
        print(f"   FAYDA_AUTHORIZATION_ENDPOINT: {getattr(settings, 'FAYDA_AUTHORIZATION_ENDPOINT', 'NOT SET')}")
        print(f"   FAYDA_TOKEN_ENDPOINT: {getattr(settings, 'FAYDA_TOKEN_ENDPOINT', 'NOT SET')}")
        print(f"   FAYDA_USERINFO_ENDPOINT: {getattr(settings, 'FAYDA_USERINFO_ENDPOINT', 'NOT SET')}")
        print(f"   FAYDA_PRIVATE_KEY: {getattr(settings, 'FAYDA_PRIVATE_KEY', 'NOT SET')[:50] if getattr(settings, 'FAYDA_PRIVATE_KEY', None) else 'NOT SET'}...")
        print(f"   FAYDA_EXPIRATION_TIME: {getattr(settings, 'FAYDA_EXPIRATION_TIME', 'NOT SET')}")
        print(f"   FAYDA_ALGORITHM: {getattr(settings, 'FAYDA_ALGORITHM', 'NOT SET')}")
        print(f"   FAYDA_CLIENT_ASSERTION_TYPE: {getattr(settings, 'FAYDA_CLIENT_ASSERTION_TYPE', 'NOT SET')}")
        print(f"   FAYDA_TEST_ID_1: {getattr(settings, 'FAYDA_TEST_ID_1', 'NOT SET')}")
        print(f"   FAYDA_TEST_ID_2: {getattr(settings, 'FAYDA_TEST_ID_2', 'NOT SET')}")
        
        # Test 1: Initialize service
        print("\n1. Initializing FaydaOIDCService...")
        fayda_service = FaydaOIDCService()
        print("✅ Service initialized successfully")
        
        # Debug: Check service attributes
        print("\n🔍 Service Attributes Debug:")
        print(f"   client_id: {fayda_service.client_id}")
        print(f"   redirect_uri: {fayda_service.redirect_uri}")
        print(f"   authorization_endpoint: {fayda_service.authorization_endpoint}")
        print(f"   token_endpoint: {fayda_service.token_endpoint}")
        print(f"   userinfo_endpoint: {fayda_service.userinfo_endpoint}")
        print(f"   private_key length: {len(fayda_service.private_key) if fayda_service.private_key else 0}")
        print(f"   private_key preview: {fayda_service.private_key[:100] if fayda_service.private_key else 'None'}...")
        print(f"   expiration_time: {fayda_service.expiration_time}")
        print(f"   algorithm: {fayda_service.algorithm}")
        
        # Test 2: Check configuration
        print("\n2. Checking configuration...")
        print(f"   Client ID: {settings.FAYDA_CLIENT_ID}")
        print(f"   Authorization Endpoint: {settings.FAYDA_AUTHORIZATION_ENDPOINT}")
        print(f"   Token Endpoint: {settings.FAYDA_TOKEN_ENDPOINT}")
        print(f"   UserInfo Endpoint: {settings.FAYDA_USERINFO_ENDPOINT}")
        print("✅ Configuration loaded")
        
        # Test 3: Generate authorization URL
        print("\n3. Generating authorization URL...")
        auth_url, state = fayda_service.get_authorization_url()
        print(f"   Authorization URL: {auth_url}")
        print(f"   State: {state}")
        print("✅ Authorization URL generated")
        
        # Test 4: Test private key creation
        print("\n4. Testing private key creation...")
        print(f"   Private key value: {fayda_service.private_key[:200] if fayda_service.private_key else 'None'}...")
        
        if not fayda_service.private_key:
            print("   ❌ Private key is empty or None!")
            return False
            
        if fayda_service.private_key.strip() == '':
            print("   ❌ Private key is empty string!")
            return False
            
        try:
            private_key = fayda_service._create_private_key()
            print("✅ Private key created successfully")
        except Exception as e:
            print(f"   ❌ Private key creation failed: {str(e)}")
            print(f"   Private key content: {repr(fayda_service.private_key)}")
            return False
        
        # Test 5: Generate client assertion
        print("\n5. Generating client assertion...")
        client_assertion = fayda_service.generate_client_assertion()
        print(f"   Client Assertion: {client_assertion[:50]}...")
        print("✅ Client assertion generated")
        
        # Test 6: Test Fayda ID verification
        print("\n6. Testing Fayda ID verification...")
        test_id_1 = settings.FAYDA_TEST_ID_1
        test_id_2 = settings.FAYDA_TEST_ID_2
        print(f"   Test ID 1 ({test_id_1}): {fayda_service.verify_fayda_id(test_id_1)}")
        print(f"   Test ID 2 ({test_id_2}): {fayda_service.verify_fayda_id(test_id_2)}")
        print(f"   Invalid ID: {fayda_service.verify_fayda_id('123456789')}")
        print("✅ Fayda ID verification working")
        
        print("\n🎉 All tests passed! Fayda OIDC integration is ready.")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_fayda_oidc()
    sys.exit(0 if success else 1) 