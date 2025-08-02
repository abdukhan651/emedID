#!/usr/bin/env python3
"""
Test script to simulate the full OIDC flow
This will help identify issues with the authorization code exchange
"""

import os
import sys
import django
from django.conf import settings

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from users.services import FaydaOIDCService

def test_full_oidc_flow():
    """Test the complete OIDC flow"""
    print("🚀 Testing Full OIDC Flow")
    print("=" * 50)
    
    try:
        # Initialize the OIDC service
        oidc_service = FaydaOIDCService()
        
        # Step 1: Generate authorization URL
        print("📋 Step 1: Generating Authorization URL...")
        auth_url, state = oidc_service.get_authorization_url()
        print(f"✅ Authorization URL: {auth_url}")
        print(f"✅ State: {state}")
        
        print("\n" + "="*60)
        print("🔗 MANUAL STEP REQUIRED:")
        print("1. Open this URL in your browser:")
        print(f"   {auth_url}")
        print("2. Complete the Fayda login process")
        print("3. Copy the authorization code from the callback URL")
        print("4. Enter the authorization code below")
        print("="*60)
        
        # Get authorization code from user
        auth_code = input("\nEnter the authorization code from the callback URL: ").strip()
        
        if not auth_code:
            print("❌ No authorization code provided")
            return
        
        print(f"\n🔄 Step 2: Exchanging Authorization Code for Token...")
        print(f"   Authorization Code: {auth_code}")
        print(f"   State: {state}")
        
        # Step 2: Exchange authorization code for token
        try:
            result = oidc_service.exchange_code_for_token(auth_code)
            print(f"✅ Token exchange successful!")
            print(f"   Access Token: {result.get('access_token', 'N/A')[:50]}...")
            print(f"   Token Type: {result.get('token_type', 'N/A')}")
            print(f"   Expires In: {result.get('expires_in', 'N/A')}")
            print(f"   Scope: {result.get('scope', 'N/A')}")
            
            # Step 3: Get user info
            if 'access_token' in result:
                print(f"\n👤 Step 3: Getting User Info...")
                try:
                    user_info = oidc_service.get_user_info(result['access_token'])
                    print(f"✅ User info retrieved successfully!")
                    print(f"   User Info: {user_info}")
                except Exception as e:
                    print(f"❌ Failed to get user info: {e}")
            
        except Exception as e:
            print(f"❌ Token exchange failed: {e}")
            
            # Additional debugging for specific errors
            if "invalid_transaction" in str(e):
                print("\n🔍 Invalid Transaction Error Analysis:")
                print("   This usually means:")
                print("   1. Authorization code has already been used")
                print("   2. Authorization code has expired")
                print("   3. Redirect URI mismatch")
                print("   4. State parameter mismatch")
                print("   5. Client ID mismatch")
                
            elif "invalid_assertion" in str(e):
                print("\n🔍 Invalid Assertion Error Analysis:")
                print("   This means the JWT client assertion is invalid:")
                print("   1. Check JWT signature")
                print("   2. Check JWT claims (iss, aud, exp, etc.)")
                print("   3. Check private key configuration")
                
            elif "invalid_client" in str(e):
                print("\n🔍 Invalid Client Error Analysis:")
                print("   This means the client is not recognized:")
                print("   1. Check client ID")
                print("   2. Check client registration")
                print("   3. Check redirect URI registration")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_full_oidc_flow() 