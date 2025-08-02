#!/usr/bin/env python3
"""
Validate JWT structure against OIDC standards
This script checks if the generated JWT meets OIDC requirements
"""

import os
import sys
import django
import jwt
from datetime import datetime, timedelta
from django.conf import settings

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from users.services import FaydaOIDCService

def validate_jwt_structure():
    """Validate the JWT structure against OIDC standards"""
    print("🔍 Validating JWT Structure Against OIDC Standards")
    print("=" * 60)
    
    try:
        oidc_service = FaydaOIDCService()
        
        # Generate JWT
        jwt_token = oidc_service.generate_client_assertion()
        
        # Decode JWT without verification
        header = jwt.get_unverified_header(jwt_token)
        payload = jwt.decode(jwt_token, options={"verify_signature": False})
        
        print("📋 JWT Analysis Results:")
        print("-" * 30)
        
        # Check header
        print("🔐 JWT Header Analysis:")
        required_headers = ['alg', 'kid', 'typ']
        for req_header in required_headers:
            if req_header in header:
                print(f"   ✅ {req_header}: {header[req_header]}")
            else:
                print(f"   ❌ {req_header}: Missing")
        
        # Check algorithm
        if header.get('alg') == 'RS256':
            print("   ✅ Algorithm: RS256 (correct)")
        else:
            print(f"   ❌ Algorithm: {header.get('alg')} (should be RS256)")
        
        # Check typ
        if header.get('typ') == 'JWT':
            print("   ✅ Type: JWT (correct)")
        else:
            print(f"   ❌ Type: {header.get('typ')} (should be JWT)")
        
        # Check payload
        print("\n📄 JWT Payload Analysis:")
        required_claims = ['iss', 'sub', 'aud', 'iat', 'exp', 'jti']
        for req_claim in required_claims:
            if req_claim in payload:
                print(f"   ✅ {req_claim}: {payload[req_claim]}")
            else:
                print(f"   ❌ {req_claim}: Missing")
        
        # Validate specific claims
        print("\n🔍 Claim Validation:")
        
        # Check issuer
        expected_iss = oidc_service.client_id
        if payload.get('iss') == expected_iss:
            print(f"   ✅ Issuer (iss): {payload.get('iss')} (correct)")
        else:
            print(f"   ❌ Issuer (iss): {payload.get('iss')} (expected: {expected_iss})")
        
        # Check subject
        expected_sub = oidc_service.client_id
        if payload.get('sub') == expected_sub:
            print(f"   ✅ Subject (sub): {payload.get('sub')} (correct)")
        else:
            print(f"   ❌ Subject (sub): {payload.get('sub')} (expected: {expected_sub})")
        
        # Check audience
        expected_aud = oidc_service.token_endpoint
        if payload.get('aud') == expected_aud:
            print(f"   ✅ Audience (aud): {payload.get('aud')} (correct)")
        else:
            print(f"   ❌ Audience (aud): {payload.get('aud')} (expected: {expected_aud})")
        
        # Check timestamps
        now = datetime.utcnow()
        iat = payload.get('iat')
        exp = payload.get('exp')
        
        if iat:
            iat_time = datetime.fromtimestamp(iat)
            time_diff = abs((now - iat_time).total_seconds())
            if time_diff < 60:  # Within 1 minute
                print(f"   ✅ Issued At (iat): {iat_time} (correct)")
            else:
                print(f"   ⚠️ Issued At (iat): {iat_time} (diff: {time_diff}s)")
        
        if exp:
            exp_time = datetime.fromtimestamp(exp)
            if exp_time > now:
                print(f"   ✅ Expires At (exp): {exp_time} (valid)")
            else:
                print(f"   ❌ Expires At (exp): {exp_time} (expired)")
        
        # Check JTI uniqueness
        jti = payload.get('jti')
        if jti and isinstance(jti, str):
            print(f"   ✅ JWT ID (jti): {jti} (present)")
        else:
            print(f"   ❌ JWT ID (jti): {jti} (should be string)")
        
        # Check expiration time
        if iat and exp:
            duration = exp - iat
            expected_duration = oidc_service.expiration_time * 60  # Convert to seconds
            if abs(duration - expected_duration) < 60:  # Within 1 minute tolerance
                print(f"   ✅ Duration: {duration}s (expected: {expected_duration}s)")
            else:
                print(f"   ⚠️ Duration: {duration}s (expected: {expected_duration}s)")
        
        # Check for extra claims
        extra_claims = set(payload.keys()) - set(required_claims)
        if extra_claims:
            print(f"   ℹ️ Extra claims: {extra_claims}")
        else:
            print(f"   ✅ No extra claims (clean)")
        
        # Overall assessment
        print("\n📊 Overall Assessment:")
        print("-" * 20)
        
        issues = []
        if header.get('alg') != 'RS256':
            issues.append("Wrong algorithm")
        if header.get('typ') != 'JWT':
            issues.append("Wrong type")
        if payload.get('iss') != expected_iss:
            issues.append("Wrong issuer")
        if payload.get('sub') != expected_sub:
            issues.append("Wrong subject")
        if payload.get('aud') != expected_aud:
            issues.append("Wrong audience")
        if not all(claim in payload for claim in required_claims):
            issues.append("Missing required claims")
        
        if not issues:
            print("   ✅ JWT structure is compliant with OIDC standards")
        else:
            print(f"   ❌ JWT has issues: {', '.join(issues)}")
        
        return len(issues) == 0
        
    except Exception as e:
        print(f"❌ Validation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    validate_jwt_structure() 