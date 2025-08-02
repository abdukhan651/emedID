#!/usr/bin/env python3
"""
Test script to debug OIDC authentication issues
This script will trigger the OIDC flow and capture detailed debugging information
"""

import os
import sys
import django
from django.conf import settings

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from users.services import FaydaOIDCService

def test_oidc_debug():
    """Test OIDC authentication with detailed debugging"""
    print("🚀 Starting OIDC Debug Test")
    print("=" * 50)
    
    try:
        # Initialize the OIDC service
        print("📋 Initializing FaydaOIDCService...")
        oidc_service = FaydaOIDCService()
        
        print(f"✅ Service initialized successfully")
        print(f"   Client ID: {oidc_service.client_id}")
        print(f"   Token Endpoint: {oidc_service.token_endpoint}")
        print(f"   Authorization Endpoint: {oidc_service.authorization_endpoint}")
        print(f"   UserInfo Endpoint: {oidc_service.userinfo_endpoint}")
        print(f"   Algorithm: {oidc_service.algorithm}")
        print(f"   Expiration Time: {oidc_service.expiration_time}")
        
        # Test JWT generation
        print("\n🔐 Testing JWT Generation...")
        print("-" * 30)
        try:
            jwt_token = oidc_service.generate_client_assertion()
            print(f"✅ JWT generated successfully")
            print(f"   JWT Length: {len(jwt_token)}")
        except Exception as e:
            print(f"❌ JWT generation failed: {e}")
            return
        
        # Test authorization URL generation
        print("\n🌐 Testing Authorization URL Generation...")
        print("-" * 40)
        try:
            auth_url, state = oidc_service.get_authorization_url()
            print(f"✅ Authorization URL generated successfully")
            print(f"   Auth URL: {auth_url}")
            print(f"   State: {state}")
        except Exception as e:
            print(f"❌ Authorization URL generation failed: {e}")
            return
        
        # Test with a mock authorization code (this will fail but show us the request details)
        print("\n🔄 Testing Token Exchange with Mock Code...")
        print("-" * 40)
        mock_code = "mock_authorization_code_for_testing"
        try:
            result = oidc_service.exchange_code_for_token(mock_code)
            print(f"✅ Token exchange succeeded (unexpected with mock code)")
        except Exception as e:
            print(f"❌ Token exchange failed (expected with mock code): {e}")
            print(f"   This is expected behavior with a mock authorization code")
        
        print("\n✅ Debug test completed successfully")
        
    except Exception as e:
        print(f"❌ Debug test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_oidc_debug() 