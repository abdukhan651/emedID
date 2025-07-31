# Healthcare App

The healthcare app provides comprehensive medical record management, patient care, and AI-powered health analysis for the eMedID system.

## Models

### Patient
- Extended patient profile with health-specific information
- Blood type, height, weight, allergies, chronic conditions
- Emergency contact information
- Consent management for data sharing and emergency access

### MedicalRecord
- Electronic Health Records (EHR)
- Different record types: consultation, test result, prescription, vaccination, surgery, imaging, lab result, emergency
- Clinical information: diagnosis, symptoms, treatment, notes
- File attachments support
- Emergency accessibility flags

### HealthMetric
- Patient health metrics tracking
- Blood pressure, heart rate, blood sugar, weight, temperature, oxygen saturation, respiratory rate
- Status tracking (normal, elevated, high, low, critical)
- Trend analysis support

### Appointment
- Appointment scheduling system
- Different appointment types: consultation, follow-up, emergency, routine checkup, specialist
- Doctor and facility information
- Status tracking: scheduled, confirmed, in progress, completed, cancelled, no show

### Prescription
- Prescription management
- Medication details: name, generic name, dosage, frequency, duration, quantity
- Prescription status and refill tracking
- Instructions, side effects, contraindications

### EmergencyContact
- Emergency contact information
- Primary contact designation
- Medical information access permissions

### EmergencyPlan
- Emergency response plan for patients
- Critical medical information for emergency situations
- DNR and organ donor preferences
- Emergency instructions

### SymptomLog
- Patient symptom tracking for AI health analysis
- Severity levels and duration tracking
- AI analysis results and recommendations
- Context information (triggers, medications taken)

### AuditLog
- Comprehensive audit trail for all healthcare data access and changes
- User activity tracking
- Resource access logging
- Security and compliance support

## API Endpoints

### Patient Management
- `GET /api/healthcare/patients/` - List patients (role-based access)
- `POST /api/healthcare/patients/` - Create new patient
- `GET /api/healthcare/patients/{id}/` - Get patient details
- `PUT /api/healthcare/patients/{id}/` - Update patient
- `GET /api/healthcare/patients/{id}/dashboard/` - Get patient dashboard data

### Medical Records
- `GET /api/healthcare/medical-records/` - List medical records
- `POST /api/healthcare/medical-records/` - Create medical record
- `GET /api/healthcare/medical-records/{id}/` - Get medical record
- `PUT /api/healthcare/medical-records/{id}/` - Update medical record
- `GET /api/healthcare/medical-records/search/` - Search medical records

### Health Metrics
- `GET /api/healthcare/health-metrics/` - List health metrics
- `POST /api/healthcare/health-metrics/` - Record health metric
- `GET /api/healthcare/health-metrics/trends/` - Get metric trends

### Appointments
- `GET /api/healthcare/appointments/` - List appointments
- `POST /api/healthcare/appointments/` - Create appointment
- `GET /api/healthcare/appointments/available-slots/` - Get available slots

### Prescriptions
- `GET /api/healthcare/prescriptions/` - List prescriptions
- `POST /api/healthcare/prescriptions/` - Create prescription
- `POST /api/healthcare/prescriptions/{id}/refill-request/` - Request refill

### Emergency Services
- `GET /api/healthcare/emergency-contacts/` - List emergency contacts
- `POST /api/healthcare/emergency-contacts/` - Create emergency contact
- `GET /api/healthcare/emergency-plans/` - List emergency plans
- `POST /api/healthcare/emergency-plans/` - Create emergency plan
- `GET /api/healthcare/emergency/access/{patient_id}/` - Emergency access to patient data

### AI Health Analysis
- `POST /api/healthcare/ai/analyze-symptoms/` - Analyze symptoms using AI
- `GET /api/healthcare/ai/health-recommendations/` - Get personalized health recommendations
- `POST /api/healthcare/ai/medication-interactions/` - Check medication interactions

### Pharmacy Services
- `POST /api/healthcare/pharmacy/verify-prescription/` - Verify prescription for pharmacy

### Audit Logs
- `GET /api/healthcare/audit/logs/` - Get audit logs (admin only)

## Services

### AIHealthService
- Symptom analysis using AI
- Health recommendations generation
- Medication interaction checking
- Personalized health insights

### EmergencyService
- Emergency contact management
- Emergency alert creation
- Emergency plan access

### AuditService
- Comprehensive audit logging
- User activity tracking
- Resource access monitoring
- Security compliance

### OfflineSyncService
- Offline data synchronization
- Pending changes tracking
- Data sync management

### ConsentService
- Patient consent management
- Consent granting and revocation
- Privacy control

## Features

### Role-Based Access Control
- Patients can only access their own data
- Doctors and nurses can access patient data they're authorized for
- Admins have full access
- Pharmacists can verify prescriptions

### AI-Powered Health Analysis
- Symptom analysis and condition prediction
- Personalized health recommendations
- Medication interaction checking
- Health trend analysis

### Emergency Access
- Quick access to critical patient information
- Emergency contact notification
- Emergency plan management
- DNR and organ donor preferences

### Audit Trail
- Complete audit logging of all actions
- User activity monitoring
- Resource access tracking
- Security and compliance support

### Offline Support
- Offline data collection
- Synchronization when online
- Rural area support

## Usage Examples

### Creating a Patient
```python
from healthcare.models import Patient
from users.models import User

user = User.objects.get(id=1)
patient = Patient.objects.create(
    user=user,
    blood_type='A+',
    height=170.0,
    weight=70.0,
    allergies=['Penicillin'],
    chronic_conditions=['Hypertension']
)
```

### Recording Health Metrics
```python
from healthcare.models import HealthMetric
from django.utils import timezone

metric = HealthMetric.objects.create(
    patient=patient,
    metric_type='blood_pressure',
    systolic=120,
    diastolic=80,
    status='normal',
    measured_at=timezone.now(),
    recorded_by=user
)
```

### AI Symptom Analysis
```python
from healthcare.services import AIHealthService

ai_service = AIHealthService()
result = ai_service.analyze_symptoms({
    'symptoms': ['headache', 'fatigue'],
    'severity': 2,
    'duration': '2 days'
})
```

### Emergency Access
```python
from healthcare.services import EmergencyService

emergency_service = EmergencyService()
emergency_data = emergency_service.get_emergency_plan(patient)
```

## Security Features

- Role-based access control
- Audit logging for all actions
- Consent-based data sharing
- Encrypted data storage
- Emergency access controls
- Privacy protection

## Testing

Run the healthcare app tests:
```bash
python manage.py test healthcare
```

## Admin Interface

The healthcare app provides comprehensive admin interfaces for all models:
- Patient management
- Medical record administration
- Health metrics monitoring
- Appointment scheduling
- Prescription management
- Emergency contact management
- Audit log review 