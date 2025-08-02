# 🔐 eMedID Authentication & Identity Architecture

## 📋 Overview

This document describes the comprehensive authentication and identity management system implemented for eMedID, providing secure, user-friendly, and privacy-respecting access for patients, doctors, and institutions in Ethiopia.

## 🎯 Architecture Goals

- **Multi-layered Identity**: Fayda ID as root of trust, eMedID for daily use
- **Flexible Authentication**: Multiple login methods for diverse user needs
- **Privacy-First**: Consent-based access with comprehensive audit trails
- **Offline Capable**: Rural health workers can function without internet
- **Emergency Ready**: Quick access to critical health information
- **Compliance**: HIPAA and Ethiopian healthcare regulations

## 🏗️ System Architecture

### Identity Layers

```
┌─────────────────────────────────────────────────────────────┐
│                    Identity Stack                           │
├─────────────────────────────────────────────────────────────┤
│  Layer 4: Public Identifiers                               │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│  │   eMedID    │ │   Phone     │ │   Email     │          │
│  │  (EMD-8723) │ │   Number    │ │   Address   │          │
│  └─────────────┘ └─────────────┘ └─────────────┘          │
├─────────────────────────────────────────────────────────────┤
│  Layer 3: Authentication Methods                           │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│  │     PIN     │ │   Biometric │ │    OTP      │          │
│  │   (6-digit) │ │  (Finger/   │ │   (SMS)     │          │
│  │             │ │    Face)    │ │             │          │
│  └─────────────┘ └─────────────┘ └─────────────┘          │
├─────────────────────────────────────────────────────────────┤
│  Layer 2: Access Tokens & Consent                          │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│  │   Consent   │ │  Emergency  │ │    QR       │          │
│  │   Tokens    │ │   Access    │ │   Codes     │          │
│  └─────────────┘ └─────────────┘ └─────────────┘          │
├─────────────────────────────────────────────────────────────┤
│  Layer 1: Root Identity (Fayda)                            │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │              Fayda ID (15-digit)                        │ │
│  │              + OIDC Integration                         │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## 🔑 Authentication Methods

### 1. Fayda OIDC Authentication
- **Purpose**: Initial registration and identity verification
- **Flow**: Redirect to VeriFayda → Biometric/ID verification → Return with user data
- **Use Case**: First-time registration, identity verification
- **Security**: Government-verified, biometric-based

### 2. eMedID + PIN Authentication
- **Purpose**: Daily login for registered users
- **Format**: `EMD-XXXX` + 6-digit PIN
- **Security**: Salted hash, rate limiting, account lockout
- **Use Case**: Regular patient access, quick login

### 3. Phone + OTP Authentication
- **Purpose**: Alternative login method
- **Flow**: Enter phone → Receive SMS OTP → Enter OTP
- **Use Case**: Users without biometric access, backup method

### 4. Biometric Authentication
- **Purpose**: Secure, convenient access
- **Types**: Fingerprint, Face recognition
- **Use Case**: Mobile app access, kiosk systems

## 🎫 Access Token System

### Token Types

1. **Consent Grant Tokens**
   - Patient grants access to healthcare provider
   - Time-limited (default: 24 hours)
   - Scope-limited access

2. **Emergency Access Tokens**
   - Created during medical emergencies
   - Short duration (30 minutes)
   - Limited to critical information

3. **QR Code Access Tokens**
   - Generated for quick patient data access
   - Scanned by healthcare providers
   - One-time use or time-limited

4. **Offline Access Tokens**
   - For rural health workers
   - Pre-downloaded patient data
   - Sync when online

### Token Lifecycle

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Created   │───▶│   Active    │───▶│   Used/     │
│             │    │             │    │  Expired    │
└─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │
       ▼                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Revoked    │    │   Scanned   │    │   Archived  │
│  (Optional) │    │   (QR Only) │    │             │
└─────────────┘    └─────────────┘    └─────────────┘
```

## 📱 User Registration Flow

### Step 1: Initial Registration
```mermaid
sequenceDiagram
    participant U as User
    participant F as Fayda
    participant S as eMedID System
    
    U->>S: Visit registration page
    U->>F: Complete OIDC login
    F->>S: Return user data (name, DoB, gender)
    S->>U: Confirm information
    U->>S: Set eMedID preferences
    U->>S: Set 6-digit PIN
    S->>U: Generate eMedID (EMD-XXXX)
    S->>U: Registration complete
```

### Step 2: Daily Login Options
```mermaid
sequenceDiagram
    participant U as User
    participant S as eMedID System
    
    Note over U,S: Option 1: eMedID + PIN
    U->>S: Enter eMedID + PIN
    S->>S: Validate credentials
    S->>U: Grant access
    
    Note over U,S: Option 2: Phone + OTP
    U->>S: Enter phone number
    S->>U: Send OTP via SMS
    U->>S: Enter OTP
    S->>U: Grant access
    
    Note over U,S: Option 3: Biometric
    U->>S: Scan fingerprint/face
    S->>S: Verify biometric
    S->>U: Grant access
```

## 🏥 Healthcare Provider Access

### Consent-Based Access Flow
```mermaid
sequenceDiagram
    participant P as Patient
    participant D as Doctor
    participant S as eMedID System
    
    D->>S: Request patient access
    S->>P: Send consent request
    P->>S: Approve/Deny access
    S->>D: Grant/Deny access token
    D->>S: Use token to access records
    S->>S: Log all access
```

### Emergency Access Flow
```mermaid
sequenceDiagram
    participant D as Doctor
    participant S as eMedID System
    participant A as Audit System
    
    D->>S: Declare emergency
    D->>S: Provide clinical justification
    S->>S: Create emergency token
    S->>D: Grant limited access
    S->>A: Log emergency access
    D->>S: Access critical patient data
    S->>A: Log all data access
```

## 🔒 Privacy & Security Features

### Data Protection
- **Encryption**: All sensitive data encrypted at rest and in transit
- **Access Control**: Role-based permissions with fine-grained control
- **Audit Trails**: Complete logging of all access and changes
- **Consent Management**: Patient controls who can access their data

### Security Measures
- **Rate Limiting**: Prevent brute force attacks on PINs
- **Account Lockout**: Temporary lockout after failed attempts
- **Token Expiration**: All access tokens have time limits
- **IP Tracking**: Monitor access patterns for suspicious activity

### Compliance
- **HIPAA Compliance**: Full audit trails and access controls
- **Ethiopian Regulations**: Adherence to local healthcare laws
- **Data Retention**: Configurable retention policies
- **Breach Notification**: Automated alerts for security incidents

## 📊 Database Schema

### Core Models

#### User Model Extensions
```python
class User(AbstractUser):
    # eMedID fields
    emed_id = CharField(max_length=20, unique=True)
    emed_id_generated_at = DateTimeField()
    emed_id_status = CharField(choices=STATUS_CHOICES)
    
    # PIN authentication
    pin_hash = CharField(max_length=255)
    pin_set_at = DateTimeField()
    pin_attempts = IntegerField(default=0)
    pin_locked_until = DateTimeField()
```

#### Access Token Model
```python
class AccessToken(models.Model):
    token_id = CharField(max_length=100, unique=True)
    token_type = CharField(choices=TOKEN_TYPES)
    patient = ForeignKey(User, related_name='access_tokens_received')
    granted_by = ForeignKey(User, related_name='access_tokens_granted')
    facility = ForeignKey(HealthcareFacility)
    access_scope = JSONField()
    expires_at = DateTimeField()
    status = CharField(choices=STATUS_CHOICES)
```

#### QR Code Access Model
```python
class QRCodeAccess(models.Model):
    qr_id = CharField(max_length=100, unique=True)
    qr_type = CharField(choices=QR_TYPES)
    patient = ForeignKey(User, related_name='qr_codes')
    access_token = ForeignKey(AccessToken)
    qr_data = TextField()
    expires_at = DateTimeField()
    is_active = BooleanField(default=True)
```

## 🚀 API Endpoints

### Authentication Endpoints
```
POST /api/users/emed-id-login/          # eMedID + PIN login
POST /api/users/set-pin/                # Set user PIN
POST /api/users/change-pin/             # Change user PIN
GET  /api/users/my-emed-id/             # Get user's eMedID
```

### Token Management
```
POST /api/users/generate-consent-token/ # Create consent token
POST /api/users/use-access-token/       # Use access token
POST /api/users/create-emergency-access/ # Emergency access
POST /api/users/end-emergency-access/   # End emergency access
```

### QR Code Management
```
POST /api/users/generate-qr-code/       # Generate QR code
POST /api/users/scan-qr-code/           # Scan QR code
```

### Offline Access
```
POST /api/users/create-offline-token/   # Create offline token
POST /api/users/validate-offline-token/ # Validate offline token
POST /api/users/sync-offline-changes/   # Sync offline changes
```

## 🔧 Implementation Guide

### Backend Setup

1. **Run Migrations**
   ```bash
   python manage.py makemigrations users
   python manage.py migrate
   ```

2. **Configure Settings**
   ```python
   # Add to settings.py
   AUTHENTICATION_BACKENDS = [
       'django.contrib.auth.backends.ModelBackend',
       'users.backends.EmedIdBackend',
   ]
   ```

3. **Initialize Permissions**
   ```bash
   python manage.py shell
   >>> from users.services import PermissionService
   >>> PermissionService.create_default_permissions()
   ```

### Frontend Integration

1. **Environment Configuration**
   Create `.env.local` file in frontend directory:
   ```bash
   # API Configuration
   NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api
   
   # Fayda OIDC Configuration
   NEXT_PUBLIC_FAYDA_CLIENT_ID=crXYIYg2cJiNTaw5t-peoPzCRo-3JATNfBd5A86U8t0
   NEXT_PUBLIC_FAYDA_REDIRECT_URI=http://localhost:3000/callback
   NEXT_PUBLIC_FAYDA_AUTHORIZATION_ENDPOINT=https://esignet.ida.fayda.et/authorize
   ```

2. **Update Login Component**
   ```typescript
   // Add eMedID login method
   const handleEmedIdLogin = async (emedId: string, pin: string) => {
     const response = await fetch('/api/users/emed-id-login/', {
       method: 'POST',
       headers: { 'Content-Type': 'application/json' },
       body: JSON.stringify({ emed_id: emedId, pin: pin })
     });
     // Handle response
   };
   ```

3. **Add Token Management**
   ```typescript
   // Store and use access tokens
   localStorage.setItem('access_token', token);
   localStorage.setItem('refresh_token', refreshToken);
   ```

4. **Fayda OIDC Integration**
   ```typescript
   // Use FaydaAuth class for OIDC flow
   import { FaydaAuth } from '@/lib/fayda-auth';
   
   // Redirect to Fayda login
   FaydaAuth.redirectToFayda();
   
   // Handle callback
   const authResult = await FaydaAuth.handleCallback(code, state);
   ```

## 📈 Monitoring & Analytics

### Key Metrics
- **Authentication Success Rate**: Track login success/failure rates
- **Token Usage**: Monitor access token creation and usage
- **Emergency Access**: Track emergency access frequency and duration
- **Offline Sync**: Monitor offline token usage and sync success

### Audit Reports
- **Access Logs**: Complete audit trail of all data access
- **Consent Reports**: Track patient consent patterns
- **Security Alerts**: Monitor for suspicious activity
- **Compliance Reports**: Generate regulatory compliance reports

## 🔮 Future Enhancements

### Planned Features
1. **Multi-Factor Authentication**: SMS + PIN + Biometric
2. **Smart Cards**: Physical eMedID cards with NFC
3. **Voice Authentication**: For illiterate users
4. **Blockchain Integration**: Immutable audit trails
5. **AI-Powered Security**: Anomaly detection and fraud prevention

### Scalability Considerations
- **Caching**: Redis for session management
- **Load Balancing**: Multiple authentication servers
- **CDN**: Global content delivery for mobile apps
- **Microservices**: Separate authentication service

## 📚 References

- [Fayda OIDC Documentation](https://docs.esignet.io/)
- [ABHA Health ID Reference](https://ndhm.gov.in/abha)
- [HIPAA Security Guidelines](https://www.hhs.gov/hipaa/for-professionals/security/)
- [Ethiopian Healthcare Regulations](https://www.moh.gov.et/)

## 🤝 Contributing

This authentication system is designed to be extensible and maintainable. When adding new features:

1. Follow the existing service pattern
2. Add comprehensive tests
3. Update documentation
4. Ensure audit logging
5. Consider privacy implications

---

**Version**: 1.0  
**Last Updated**: December 2024  
**Maintainer**: eMedID Development Team 