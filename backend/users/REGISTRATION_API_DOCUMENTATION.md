# eMedID User Registration API Documentation

## Overview

This document describes the enhanced user registration workflows for the eMedID system. The registration process is role-based and integrates with the Fayda digital identity system.

## Base URL

```
http://localhost:8000/api/users/
```

## Authentication

Most registration endpoints require authentication with admin privileges. Patient registration endpoints are publicly accessible.

## Registration Workflows

### 1. Healthcare Provider Registration

**Endpoint:** `POST /api/users/register/healthcare-provider/`

**Description:** Register doctors, nurses, and health workers

**Authentication:** Required (Admin role)

**Request Body:**
```json
{
    "fayda_id": "3126894653473958",
    "first_name": "Dr. John",
    "last_name": "Doe",
    "email": "john.doe@hospital.com",
    "phone_number": "+251912345678",
    "role": "doctor",
    "facility_id": 1,
    "license_number": "MD123456",
    "specialization": "Cardiology",
    "documents": [
        {
            "type": "medical_license",
            "name": "Medical License",
            "file": "<file_data>",
            "size": 1024000,
            "mime_type": "application/pdf"
        }
    ]
}
```

**Response:**
```json
{
    "success": true,
    "message": "Healthcare provider registered successfully",
    "data": {
        "user_id": 123,
        "user_role_id": 456,
        "facility_staff_id": 789,
        "temp_password": "tempPass123!",
        "verification_required": true
    }
}
```

**Notes:**
- `documents` field is optional
- If no documents provided, user is auto-approved
- Temporary password is generated for new users
- Fayda ID verification is performed automatically

### 2. Pharmacist Registration

**Endpoint:** `POST /api/users/register/pharmacist/`

**Description:** Register pharmacists for licensed pharmacies

**Authentication:** Required (Admin role)

**Request Body:**
```json
{
    "fayda_id": "6230247319356120",
    "first_name": "Jane",
    "last_name": "Smith",
    "email": "jane.smith@pharmacy.com",
    "phone_number": "+251912345679",
    "pharmacy_id": 2,
    "license_number": "PH123456",
    "documents": [
        {
            "type": "pharmacy_license",
            "name": "Pharmacy License",
            "file": "<file_data>",
            "size": 1024000,
            "mime_type": "application/pdf"
        }
    ]
}
```

**Response:**
```json
{
    "success": true,
    "message": "Pharmacist registered successfully",
    "data": {
        "user_id": 124,
        "user_role_id": 457,
        "facility_staff_id": 790,
        "temp_password": "tempPass456!",
        "verification_required": true
    }
}
```

### 3. Patient Registration

**Endpoint:** `POST /api/users/register/patient/`

**Description:** Register patients (automatic or self-registration)

**Authentication:** Not required

**Request Body:**
```json
{
    "fayda_id": "3126894653473958",
    "consent_data": {
        "data_consent": true,
        "data_sharing_consent": true,
        "emergency_access_consent": true
    }
}
```

**Response:**
```json
{
    "success": true,
    "message": "Patient registered successfully",
    "data": {
        "user_id": 125,
        "user_role_id": 458,
        "patient_profile_id": 789,
        "is_new_registration": true
    }
}
```

### 4. System Admin Registration

**Endpoint:** `POST /api/users/register/system-admin/`

**Description:** Register system administrators and regional health managers

**Authentication:** Required (Admin role)

**Request Body:**
```json
{
    "fayda_id": "3126894653473958",
    "first_name": "Admin",
    "last_name": "User",
    "email": "admin@moh.gov.et",
    "phone_number": "+251912345680",
    "admin_level": "regional_manager",
    "region": "Addis Ababa",
    "credentials": {
        "documents": [
            {
                "type": "moh_approval",
                "name": "MoH Approval Document",
                "file": "<file_data>",
                "size": 1024000,
                "mime_type": "application/pdf"
            }
        ]
    }
}
```

**Response:**
```json
{
    "success": true,
    "message": "System admin registered successfully",
    "data": {
        "user_id": 126,
        "user_role_id": 459,
        "temp_password": "tempPass789!",
        "verification_required": true
    }
}
```

### 5. Auto-Patient Registration

**Endpoint:** `POST /api/users/register/auto-patient/`

**Description:** Automatically register patient on first Fayda login

**Authentication:** Not required

**Request Body:**
```json
{
    "fayda_id": "3126894653473958"
}
```

**Response:**
```json
{
    "success": true,
    "message": "Patient auto-registered successfully",
    "data": {
        "user_id": 127,
        "user_role_id": 460,
        "patient_profile_id": 790,
        "is_new_registration": true
    }
}
```

### 6. Registration Status Check

**Endpoint:** `GET /api/users/register/status/?fayda_id=3126894653473958`

**Description:** Check registration status for a Fayda ID

**Authentication:** Required

**Response:**
```json
{
    "success": true,
    "data": {
        "user_exists": true,
        "fayda_verified": true,
        "roles": [
            {
                "role": "patient",
                "verified": true
            },
            {
                "role": "doctor",
                "verified": false
            }
        ],
        "primary_role": "patient"
    }
}
```

## Fayda Integration

### Fayda ID Verification

All registration workflows include automatic Fayda ID verification:

1. **Test IDs:** The system recognizes test Fayda IDs from environment variables
2. **Format Validation:** Validates 16-digit numeric format
3. **API Integration:** In production, calls actual Fayda verification API

### Fayda OIDC Configuration

The system uses the following Fayda OIDC parameters from `env.example`:

```env
FAYDA_CLIENT_ID=crXYIYg2cJiNTaw5t-peoPzCRo-3JATNfBd5A86U8t0
FAYDA_REDIRECT_URI=http://localhost:3000/callback
FAYDA_AUTHORIZATION_ENDPOINT=https://esignet.ida.fayda.et/authorize
FAYDA_TOKEN_ENDPOINT=https://esignet.ida.fayda.et/v1/esignet/oauth/v2/token
FAYDA_USERINFO_ENDPOINT=https://esignet.ida.fayda.et/v1/esignet/oidc/userinfo
FAYDA_TEST_ID_1=3126894653473958
FAYDA_TEST_ID_2=6230247319356120
```

## Document Verification (Optional)

### Supported Document Types

- `medical_license` - Medical professional license
- `nursing_license` - Nursing license
- `pharmacy_license` - Pharmacy license
- `specialization_certificate` - Specialization certificate
- `moh_approval` - Ministry of Health approval
- `id_document` - ID document
- `other` - Other documents

### Document Upload Process

1. Documents are uploaded during registration (optional)
2. If documents provided, verification request is created
3. Admin reviews and approves/rejects documents
4. User role is verified upon approval

### Auto-Approval

If no documents are provided:
- Healthcare providers: Auto-approved with basic verification
- Pharmacists: Auto-approved with license number
- System admins: Auto-approved (for testing)

## Error Handling

### Common Error Responses

**Invalid Fayda ID:**
```json
{
    "success": false,
    "error": "Fayda ID verification failed"
}
```

**Missing Required Fields:**
```json
{
    "success": false,
    "error": "Registration failed: Missing required field: facility_id"
}
```

**Facility Not Found:**
```json
{
    "success": false,
    "error": "Registration failed: HealthcareFacility matching query does not exist."
}
```

**Permission Denied:**
```json
{
    "success": false,
    "error": "You do not have permission to perform this action."
}
```

## Security Features

### Audit Logging

All registration activities are logged with:
- User performing the action
- Action type and details
- Resource information
- Timestamp and IP address
- Severity level

### Permission Checks

- Admin role required for provider/pharmacist/admin registration
- Fayda ID verification for all registrations
- Facility-specific permissions for staff assignments

### Data Validation

- Fayda ID format validation
- Email format validation
- Phone number validation
- Required field validation
- Document type validation

## Workflow Examples

### Example 1: Register a Doctor

```bash
curl -X POST http://localhost:8000/api/users/register/healthcare-provider/ \
  -H "Authorization: Bearer <admin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "fayda_id": "3126894653473958",
    "first_name": "Dr. John",
    "last_name": "Doe",
    "email": "john.doe@hospital.com",
    "phone_number": "+251912345678",
    "role": "doctor",
    "facility_id": 1,
    "license_number": "MD123456",
    "specialization": "Cardiology"
  }'
```

### Example 2: Register a Patient

```bash
curl -X POST http://localhost:8000/api/users/register/patient/ \
  -H "Content-Type: application/json" \
  -d '{
    "fayda_id": "3126894653473958",
    "consent_data": {
      "data_consent": true,
      "data_sharing_consent": true,
      "emergency_access_consent": true
    }
  }'
```

### Example 3: Check Registration Status

```bash
curl -X GET "http://localhost:8000/api/users/register/status/?fayda_id=3126894653473958" \
  -H "Authorization: Bearer <user_token>"
```

## Integration Notes

### Frontend Integration

1. **Admin Portal:** Use healthcare provider and pharmacist registration endpoints
2. **Patient Portal:** Use patient registration endpoint
3. **Fayda Login:** Call auto-patient registration after successful OIDC authentication

### Testing

Use the test Fayda IDs provided in the environment:
- `3126894653473958` - Test User 1
- `6230247319356120` - Test User 2

### Production Deployment

1. Update Fayda OIDC configuration with production values
2. Implement actual Fayda API integration
3. Configure document storage (S3, etc.)
4. Set up email notifications for temporary passwords
5. Configure audit log retention policies 