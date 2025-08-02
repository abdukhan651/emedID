# eMedID Healthcare API Documentation

## 🏥 Institution Management APIs

### Healthcare Facilities

#### List Facilities
```
GET /api/facilities/
```
**Query Parameters:**
- `facility_type`: Filter by facility type (hospital, clinic, laboratory, pharmacy, etc.)
- `status`: Filter by registration status (pending, active, suspended, revoked, inactive)
- `region`: Filter by region
- `city`: Filter by city
- `search`: Search by facility name or ID
- `ordering`: Sort by field (name, created_at, etc.)

**Response:**
```json
{
  "count": 10,
  "next": "http://localhost:8000/api/facilities/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "facility_id": "HOSP001",
      "name": "St. Paul's Hospital",
      "facility_type": "hospital",
      "facility_type_display": "Hospital",
      "registration_status": "active",
      "registration_status_display": "Active",
      "address": "123 Main Street",
      "city": "Addis Ababa",
      "region": "Addis Ababa",
      "staff_count": 45,
      "patient_count": 1250,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

#### Create Facility
```
POST /api/facilities/
```
**Request Body:**
```json
{
  "facility_id": "HOSP002",
  "name": "Black Lion Hospital",
  "facility_type": "hospital",
  "address": "456 Health Avenue",
  "city": "Addis Ababa",
  "region": "Addis Ababa",
  "phone_number": "+251911234567",
  "email": "admin@blacklion.gov.et",
  "administrator_name": "Dr. Abebe Kebede",
  "administrator_contact": "+251922345678",
  "administrator_email": "abebe.kebede@blacklion.gov.et",
  "has_laboratory_services": true,
  "has_pharmacy_services": true,
  "has_emergency_services": true,
  "can_share_records": true,
  "can_access_shared_records": true
}
```

#### Get Facility Statistics
```
GET /api/facilities/{id}/statistics/
```
**Response:**
```json
{
  "facility_id": "HOSP001",
  "facility_name": "St. Paul's Hospital",
  "total_staff": 45,
  "verified_staff": 42,
  "total_patients": 1250,
  "total_records": 5670,
  "shared_records_count": 890,
  "access_requests_count": 23,
  "last_activity": "2024-01-15T14:30:00Z"
}
```

#### Get Facility Staff
```
GET /api/facilities/{id}/staff/
```
**Query Parameters:**
- `role`: Filter by staff role (doctor, nurse, pharmacist, etc.)
- `verification_status`: Filter by verification status

#### Get Facility Patients
```
GET /api/facilities/{id}/patients/
```

### Facility Staff Management

#### List Staff Members
```
GET /api/staff/
```
**Query Parameters:**
- `facility`: Filter by facility ID
- `role`: Filter by staff role (doctor, nurse, pharmacist, etc.)
- `verification_status`: Filter by verification status (pending, verified, rejected, expired)
- `is_active`: Filter by active status (true/false)
- `search`: Search by name or staff ID
- `ordering`: Sort by field (facility__name, role, etc.)

**Response:**
```json
{
  "count": 25,
  "next": "http://localhost:8000/api/staff/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "user": 123,
      "user_name": "Dr. Abebe Kebede",
      "user_email": "abebe.kebede@hospital.gov.et",
      "facility": 1,
      "facility_name": "St. Paul's Hospital",
      "staff_id": "DOC001",
      "role": "doctor",
      "role_display": "Doctor",
      "verification_status": "verified",
      "verification_status_display": "Verified",
      "is_active": true,
      "license_number": "MD123456",
      "specialization": "Cardiology",
      "can_create_records": true,
      "can_access_shared_records": true,
      "can_verify_other_staff": false,
      "can_manage_facility": false,
      "assigned_date": "2024-01-15T10:30:00Z",
      "created_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

#### Create Complete Staff Member
```
POST /api/staff/create_staff_member/
```
**Request Body:**
```json
{
  "username": "dr.tesfaye",
  "email": "tesfaye.worku@hospital.gov.et",
  "first_name": "Tesfaye",
  "last_name": "Worku",
  "phone_number": "+251911234567",
  "date_of_birth": "1985-03-15",
  "address": "123 Medical Street, Addis Ababa",
  "facility": 1,
  "staff_id": "DOC002",
  "role": "doctor",
  "is_primary_facility": true,
  "license_number": "MD789012",
  "specialization": "Neurology",
  "qualifications": ["MD", "Neurology Specialist"],
  "can_create_records": true,
  "can_access_shared_records": true,
  "can_verify_other_staff": false,
  "can_manage_facility": false,
  "assignment_reason": "New neurology department"
}
```

**Response:**
```json
{
  "message": "Staff member created successfully",
  "staff_member": {
    "id": 2,
    "user_name": "Dr. Tesfaye Worku",
    "user_email": "tesfaye.worku@hospital.gov.et",
    "facility_name": "St. Paul's Hospital",
    "staff_id": "DOC002",
    "role": "doctor",
    "verification_status": "verified",
    "is_active": true
  },
  "temporary_password": "Kj8mN2pQ9xYz",
  "user_id": 124,
  "username": "dr.tesfaye"
}
```

#### Assign Role to Existing User
```
POST /api/staff/{id}/assign_role/
```
**Request Body:**
```json
{
  "user": 125,
  "role": "nurse",
  "is_primary": false,
  "assigned_reason": "Additional role for emergency department"
}
```

#### Grant Permission to User
```
POST /api/staff/{id}/grant_permission/
```
**Request Body:**
```json
{
  "user": 125,
  "permission_code": "medical_record_create",
  "is_granted": true,
  "assigned_reason": "Emergency department access",
  "expiry_date": "2024-12-31T23:59:59Z"
}
```

#### Approve/Reject Staff Member
```
POST /api/staff/{id}/approve_staff/
```
**Request Body (Approve):**
```json
{
  "action": "approve",
  "verification_notes": "All documents verified and credentials confirmed"
}
```

**Request Body (Reject):**
```json
{
  "action": "reject",
  "rejection_reason": "Incomplete documentation",
  "verification_notes": "License verification failed"
}
```

#### Get Pending Approvals
```
GET /api/staff/pending_approvals/
```
**Response:**
```json
{
  "pending_staff": [
    {
      "id": 3,
      "user_name": "Nurse Sarah Johnson",
      "staff_id": "NUR001",
      "role": "nurse",
      "verification_status": "pending",
      "facility_name": "St. Paul's Hospital"
    }
  ],
  "pending_requests": [
    {
      "id": 1,
      "user": "Dr. Maria Santos",
      "requested_role": "Doctor",
      "reason": "Medical license obtained",
      "created_at": "2024-01-15T14:30:00Z"
    }
  ],
  "total_pending": 2
}
```

### Facility Role Verification Management

#### List Verification Requests
```
GET /api/facility-verifications/list_requests/
```
**Query Parameters:**
- `status`: Filter by status (pending, approved, rejected, cancelled)
- `role`: Filter by requested role
- `search`: Search by user name or email

**Response:**
```json
{
  "count": 5,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "user": "Dr. Maria Santos",
      "user_email": "maria.santos@hospital.gov.et",
      "requested_role": "Doctor",
      "request_type": "New Role Request",
      "status": "Pending Review",
      "reason": "Medical license obtained from medical board",
      "created_at": "2024-01-15T14:30:00Z",
      "reviewed_by": null,
      "review_date": null
    }
  ]
}
```

#### Approve Verification Request
```
POST /api/facility-verifications/{id}/approve_request/
```
**Request Body:**
```json
{
  "admin_notes": "License verified with medical board"
}
```

#### Reject Verification Request
```
POST /api/facility-verifications/{id}/reject_request/
```
**Request Body:**
```json
{
  "rejection_reason": "License verification failed",
  "admin_notes": "Contact medical board for verification"
}
```

## 🔐 Security Features

### Authentication & Authorization
- All endpoints require authentication via JWT tokens
- Role-based access control (RBAC) for all operations
- Facility-specific data isolation
- Audit logging for all administrative actions

### Audit Compliance
- Complete audit trail for all staff management operations
- HIPAA-compliant data access logging
- Role verification tracking
- Permission assignment history

### Data Protection
- Facility admins can only access their facility's data
- Cross-facility access requires explicit permissions
- Temporary passwords for new staff members
- Permission expiry dates for time-limited access

## 📊 Facility Administration Workflow

### 1. Staff Onboarding
1. **Create Staff Member** (`POST /api/staff/create_staff_member/`)
   - Creates User account
   - Assigns UserRole
   - Creates FacilityStaff record
   - Auto-verifies credentials
   - Generates temporary password

2. **Assign Additional Roles** (`POST /api/staff/{id}/assign_role/`)
   - Add multiple roles to existing staff
   - Set primary role designation

3. **Grant Permissions** (`POST /api/staff/{id}/grant_permission/`)
   - Grant specific permissions
   - Set permission expiry dates
   - Override role-based permissions

### 2. Staff Verification
1. **Review Pending Approvals** (`GET /api/staff/pending_approvals/`)
   - View staff pending verification
   - View role verification requests

2. **Approve/Reject Staff** (`POST /api/staff/{id}/approve_staff/`)
   - Approve or reject staff members
   - Provide verification notes

3. **Manage Role Requests** (`GET /api/facility-verifications/list_requests/`)
   - Review role verification requests
   - Approve/reject role assignments

### 3. Ongoing Management
1. **Monitor Staff** (`GET /api/staff/`)
   - View all staff members
   - Filter by role, status, facility
   - Track verification status

2. **Facility Statistics** (`GET /api/facilities/{id}/statistics/`)
   - View facility performance metrics
   - Monitor staff and patient counts

## 🎯 Key Benefits

✅ **Complete Staff Lifecycle Management**
- From creation to retirement
- Role and permission management
- Verification workflows

✅ **Facility-Specific Administration**
- Each facility manages its own staff
- Isolated data and permissions
- Local approval workflows

✅ **Compliance & Security**
- Full audit trail
- HIPAA compliance
- Role-based access control

✅ **Scalable Architecture**
- Supports multiple facilities
- Cross-facility record sharing
- National network integration

### Facility Staff Management

#### List Staff
```
GET /api/staff/
```
**Query Parameters:**
- `facility`: Filter by facility ID
- `role`: Filter by role
- `verification_status`: Filter by verification status
- `is_active`: Filter by active status
- `search`: Search by name or staff ID

**Response:**
```json
{
  "count": 45,
  "results": [
    {
      "id": 1,
      "user_name": "Dr. Alemayehu Tadesse",
      "user_email": "alemayehu.tadesse@stpauls.gov.et",
      "facility_name": "St. Paul's Hospital",
      "staff_id": "DOC001",
      "role": "doctor",
      "role_display": "Doctor",
      "verification_status": "verified",
      "verification_status_display": "Verified",
      "is_active": true,
      "license_number": "MD123456",
      "specialization": "Cardiology",
      "facility_permissions": ["create_records", "access_shared_records", "prescribe_medications"]
    }
  ]
}
```

#### Create Staff Member
```
POST /api/staff/
```
**Request Body:**
```json
{
  "user": 123,
  "facility": 1,
  "staff_id": "DOC002",
  "role": "doctor",
  "license_number": "MD789012",
  "specialization": "Pediatrics",
  "qualifications": ["MBBS", "MD Pediatrics"],
  "assignment_reason": "New pediatrician joining the department",
  "can_create_records": true,
  "can_access_shared_records": true,
  "can_verify_other_staff": false,
  "can_manage_facility": false
}
```

#### Verify Staff Member
```
POST /api/staff/{id}/verify/
```
**Request Body:**
```json
{
  "verification_status": "verified",
  "verification_notes": "All documents verified. License is valid."
}
```

#### Get Staff Permissions
```
GET /api/staff/{id}/permissions/
```
**Response:**
```json
{
  "staff_id": "DOC001",
  "staff_name": "Dr. Alemayehu Tadesse",
  "facility": "St. Paul's Hospital",
  "role": "Doctor",
  "permissions": ["create_records", "access_shared_records", "prescribe_medications"],
  "can_perform_actions": {
    "create_records": true,
    "access_shared_records": true,
    "prescribe_medications": true,
    "verify_staff": false,
    "manage_facility": false
  }
}
```

### Cross-Facility Record Access

#### Request Access to Patient Records
```
POST /api/cross-facility-access/request_access/
```
**Request Body:**
```json
{
  "requesting_facility": 2,
  "patient_id": "FAYDA123456789",
  "record_ids": ["uuid1", "uuid2"],
  "access_purpose": "Emergency treatment",
  "clinical_justification": "Patient presenting with chest pain, need to review cardiac history",
  "emergency_access": true
}
```
**Response:**
```json
{
  "access_granted": true,
  "records_available": [
    {
      "id": "uuid1",
      "title": "Cardiac Consultation",
      "record_type": "consultation",
      "originating_facility_name": "St. Paul's Hospital",
      "sharing_level": "emergency_only",
      "visit_date": "2024-01-10",
      "diagnosis": "Hypertension",
      "treatment": "Amlodipine 5mg daily"
    }
  ],
  "access_reason": "Emergency access granted",
  "consent_required": false,
  "emergency_override": true,
  "total_records_found": 5,
  "accessible_records_count": 3
}
```

#### Get Shared Records
```
GET /api/cross-facility-access/shared_records/
```
**Query Parameters:**
- `facility_id`: Required - ID of the requesting facility
- `patient_id`: Optional - Filter by patient ID

## 🏥 Healthcare Data APIs

### Patients

#### List Patients
```
GET /api/patients/
```
**Query Parameters:**
- `facility`: Filter by primary facility
- `search`: Search by name or email
- `blood_type`: Filter by blood type

#### Create Patient
```
POST /api/patients/
```
**Request Body:**
```json
{
  "user": 456,
  "blood_type": "O+",
  "height": 175.5,
  "weight": 70.2,
  "allergies": ["Penicillin", "Sulfa drugs"],
  "chronic_conditions": ["Hypertension", "Diabetes Type 2"],
  "primary_facility": 1,
  "data_sharing_consent": true,
  "emergency_access_consent": true
}
```

### Medical Records

#### List Medical Records
```
GET /api/medical-records/
```
**Query Parameters:**
- `facility_id`: Filter by originating facility
- `patient_id`: Filter by patient ID
- `record_type`: Filter by record type
- `sharing_level`: Filter by sharing level
- `search`: Search by title or description

#### Create Medical Record
```
POST /api/medical-records/
```
**Request Body:**
```json
{
  "patient": 123,
  "record_type": "consultation",
  "title": "Annual Checkup",
  "description": "Routine annual health checkup",
  "provider_name": "Dr. Alemayehu Tadesse",
  "provider_id": "DOC001",
  "originating_facility": 1,
  "diagnosis": "Healthy",
  "symptoms": [],
  "treatment": "Continue healthy lifestyle",
  "visit_date": "2024-01-15",
  "sharing_level": "consent_required",
  "consent_for_sharing": true,
  "is_emergency_accessible": false
}
```

### Health Metrics

#### List Health Metrics
```
GET /api/health-metrics/
```
**Query Parameters:**
- `patient`: Filter by patient ID
- `metric_type`: Filter by metric type
- `status`: Filter by status

#### Create Health Metric
```
POST /api/health-metrics/
```
**Request Body:**
```json
{
  "patient": 123,
  "metric_type": "blood_pressure",
  "systolic": 120,
  "diastolic": 80,
  "status": "normal",
  "measured_at": "2024-01-15T10:00:00Z",
  "recorded_by": 456,
  "notes": "Patient's blood pressure is within normal range"
}
```

### Appointments

#### List Appointments
```
GET /api/appointments/
```
**Query Parameters:**
- `patient`: Filter by patient ID
- `status`: Filter by appointment status
- `scheduled_date`: Filter by date

#### Create Appointment
```
POST /api/appointments/
```
**Request Body:**
```json
{
  "patient": 123,
  "title": "Follow-up Consultation",
  "description": "Follow-up for diabetes management",
  "appointment_type": "follow_up",
  "scheduled_date": "2024-01-20",
  "scheduled_time": "14:30:00",
  "duration": 30,
  "doctor_name": "Dr. Alemayehu Tadesse",
  "doctor_id": "DOC001",
  "facility_name": "St. Paul's Hospital"
}
```

### Prescriptions

#### List Prescriptions
```
GET /api/prescriptions/
```
**Query Parameters:**
- `patient`: Filter by patient ID
- `status`: Filter by prescription status

#### Create Prescription
```
POST /api/prescriptions/
```
**Request Body:**
```json
{
  "patient": 123,
  "medical_record": "uuid1",
  "medication_name": "Metformin",
  "generic_name": "Metformin Hydrochloride",
  "dosage": "500mg",
  "frequency": "Twice daily",
  "duration": "30 days",
  "quantity": "60 tablets",
  "prescribed_by": "Dr. Alemayehu Tadesse",
  "prescribed_date": "2024-01-15",
  "instructions": "Take with meals",
  "side_effects": "May cause nausea initially"
}
```

## 🔐 Authentication & Permissions

All API endpoints require authentication using JWT tokens:

```
Authorization: Bearer <your_jwt_token>
```

### Role-Based Access Control

- **Patients**: Can access their own data only
- **Doctors**: Can create records, access shared records, prescribe medications
- **Nurses**: Can create records, access shared records, administer medications
- **Pharmacists**: Can access shared records, dispense medications, verify prescriptions
- **Administrators**: Can manage facilities, verify staff, access audit logs

## 📊 Audit & Compliance

All API actions are automatically logged for audit purposes:

- **Data Access**: All record access is logged with user, timestamp, and purpose
- **Cross-Facility Access**: Special logging for inter-facility data sharing
- **Staff Actions**: All staff assignments and verifications are tracked
- **Consent Management**: Patient consent changes are logged

## 🚨 Emergency Access

Emergency access bypasses normal consent requirements:

```
GET /api/emergency-access/{patient_id}/
```

**Response:**
```json
{
  "patient_info": {
    "name": "Alemayehu Tadesse",
    "blood_type": "O+",
    "allergies": ["Penicillin"],
    "emergency_contact": "+251911234567"
  },
  "critical_records": [
    {
      "title": "Emergency Plan",
      "emergency_instructions": "Patient has pacemaker",
      "current_medications": ["Warfarin", "Metformin"]
    }
  ],
  "access_granted": true,
  "emergency_override": true
}
```

## 📈 Statistics & Analytics

### Provider Dashboard Stats
```
GET /api/provider/dashboard-stats/
```

### Facility Statistics
```
GET /api/facilities/{id}/statistics/
```

## 🔍 Search & Filtering

Most list endpoints support:
- **Search**: Text search across relevant fields
- **Filtering**: Filter by specific criteria
- **Pagination**: Page-based results
- **Ordering**: Sort by different fields

## 📝 Error Handling

Standard HTTP status codes:
- `200`: Success
- `201`: Created
- `400`: Bad Request
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Not Found
- `500`: Internal Server Error

Error responses include detailed messages:
```json
{
  "error": "Validation failed",
  "details": {
    "facility_id": ["A facility with this ID already exists."]
  }
}
```

## 🚀 Getting Started

1. **Obtain JWT Token**: Authenticate via `/api/auth/login/`
2. **Set Authorization Header**: Include token in all requests
3. **Start with Facilities**: Create or list healthcare facilities
4. **Add Staff**: Assign healthcare workers to facilities
5. **Register Patients**: Create patient profiles
6. **Create Records**: Start building medical records
7. **Enable Sharing**: Configure cross-facility record sharing

This API provides a complete foundation for a national healthcare information system with full audit trails, role-based access control, and cross-facility data sharing capabilities. 