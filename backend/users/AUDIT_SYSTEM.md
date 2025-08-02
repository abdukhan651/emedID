# Audit and Compliance System

This document describes the comprehensive audit and compliance system implemented in the eMedID application.

## Overview

The audit system provides comprehensive logging and monitoring capabilities to ensure HIPAA compliance and maintain detailed audit trails for all system activities.

## Components

### 1. Database Models

#### AuditLog
- **Purpose**: General system audit logging
- **Fields**: action, severity, resource_type, resource_id, user, timestamp, etc.
- **Use Cases**: Login/logout, CRUD operations, security events

#### DataAccessLog
- **Purpose**: HIPAA-compliant data access tracking
- **Fields**: access_type, data_type, patient_id, purpose, clinical_justification
- **Use Cases**: Patient record access, medical data viewing/modification

#### ConsentLog
- **Purpose**: Consent management tracking
- **Fields**: consent_type, consent_action, consent_id, patient_id, consent_text
- **Use Cases**: Data processing consent, treatment consent, research consent

#### ComplianceReport
- **Purpose**: Compliance reporting and documentation
- **Fields**: report_type, status, report_period, report_data
- **Use Cases**: HIPAA audits, access reviews, compliance summaries

### 2. Middleware

#### AuditMiddleware
- Automatically logs all HTTP requests/responses
- Determines action type based on HTTP method and path
- Sets severity based on response status codes
- Extracts resource information from URLs

#### DataAccessMiddleware
- Specifically tracks healthcare data access
- Logs patient record access for HIPAA compliance
- Records access purpose and clinical justification
- Tracks session information

#### SecurityMiddleware
- Monitors for suspicious activity patterns
- Detects potential security threats
- Logs security alerts and incidents

### 3. Services

#### AuditService
- `log_audit_event()`: Log general audit events
- `log_data_access()`: Log data access for HIPAA compliance
- `log_consent()`: Log consent events
- `generate_compliance_report()`: Generate compliance reports

### 4. Decorators

#### @audit_log
```python
@audit_log(action='create', severity='medium', resource_type='patient_record')
def create_patient(request):
    # View logic here
    pass
```

#### @audit_data_access
```python
@audit_data_access(data_type='patient_record', access_type='view', purpose='treatment')
def view_patient_record(request, patient_id):
    # View logic here
    pass
```

#### @audit_consent
```python
@audit_consent(consent_type='data_processing', consent_action='granted')
def grant_consent(request):
    # View logic here
    pass
```

## Configuration

### Settings (settings.py)
```python
AUDIT_SETTINGS = {
    'ENABLE_AUDIT_LOGGING': True,
    'ENABLE_DATA_ACCESS_LOGGING': True,
    'ENABLE_CONSENT_LOGGING': True,
    'ENABLE_SECURITY_MONITORING': True,
    'AUDIT_LOG_RETENTION_DAYS': 2555,  # 7 years for HIPAA
    'SENSITIVE_FIELDS': ['password', 'ssn', 'medical_record_number'],
    'SKIP_AUDIT_PATHS': ['/static/', '/media/'],
    # ... more settings
}
```

### Middleware Configuration
```python
MIDDLEWARE = [
    # ... other middleware
    'users.middleware.AuditMiddleware',
    'users.middleware.DataAccessMiddleware',
    'users.middleware.SecurityMiddleware',
]
```

## Usage Examples

### Manual Audit Logging
```python
from users.services import AuditService

# Log a custom audit event
AuditService.log_audit_event(
    user=request.user,
    action='export_data',
    severity='high',
    description='Patient data exported',
    resource_type='patient_record',
    resource_id='123'
)
```

### Data Access Logging
```python
# Log data access for HIPAA compliance
AuditService.log_data_access(
    user=request.user,
    access_type='view',
    data_type='patient_record',
    patient_id='P123',
    purpose='treatment',
    clinical_justification='Reviewing patient history for diagnosis'
)
```

### Consent Logging
```python
# Log consent event
AuditService.log_consent(
    user=request.user,
    consent_type='data_processing',
    consent_action='granted',
    patient_id='P123',
    consent_text='I consent to data processing for treatment purposes'
)
```

## API Endpoints

### Audit Logs
- `GET /api/users/audit/logs/` - List audit logs
- `GET /api/users/audit/logs/{id}/` - Get specific audit log
- `POST /api/users/audit/logs/export/` - Export audit logs

### Data Access Logs
- `GET /api/users/data-access/logs/` - List data access logs
- `GET /api/users/data-access/logs/{id}/` - Get specific data access log

### Consent Logs
- `GET /api/users/consent/logs/` - List consent logs
- `GET /api/users/consent/logs/{id}/` - Get specific consent log

### Compliance Reports
- `GET /api/users/compliance/reports/` - List compliance reports
- `POST /api/users/compliance/reports/generate/` - Generate new report

## Testing

Run the audit system test:
```bash
python manage.py test_audit
```

This command will:
1. Create test audit logs
2. Create test data access logs
3. Create test consent logs
4. Display a summary of the audit system status

## HIPAA Compliance Features

### Required Logging
- ✅ User authentication and authorization
- ✅ Data access (view, create, modify, delete)
- ✅ Data exports and sharing
- ✅ Consent management
- ✅ Security incidents

### Data Retention
- ✅ 7-year retention period (configurable)
- ✅ Secure storage with indexes for performance
- ✅ Automated cleanup of expired logs

### Access Controls
- ✅ Role-based access to audit logs
- ✅ Permission-based viewing restrictions
- ✅ Secure API endpoints with authentication

### Reporting
- ✅ Compliance report generation
- ✅ Audit trail export capabilities
- ✅ Data access review reports
- ✅ Security incident reports

## Security Considerations

1. **Sensitive Data Protection**: Sensitive fields are automatically redacted in logs
2. **Access Control**: Only authorized users can view audit logs
3. **Tamper Prevention**: Audit logs are append-only and cannot be modified
4. **Performance**: Database indexes optimize query performance
5. **Monitoring**: Security middleware detects suspicious activity

## Maintenance

### Log Cleanup
```python
# Clean up old audit logs (run periodically)
from users.services import AuditService
AuditService.cleanup_old_logs()
```

### Performance Monitoring
- Monitor database size and query performance
- Consider archiving old logs to separate storage
- Review and optimize indexes as needed

### Compliance Reviews
- Regularly review audit logs for compliance
- Generate and review compliance reports
- Update audit policies as needed 