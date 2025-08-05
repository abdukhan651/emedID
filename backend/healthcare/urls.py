from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create router for ViewSets
router = DefaultRouter()

# Institution Management Routes
router.register(r'facilities', views.HealthcareFacilityViewSet, basename='facility')
router.register(r'staff', views.FacilityStaffViewSet, basename='staff')
router.register(r'cross-facility-access', views.CrossFacilityAccessViewSet, basename='cross-facility-access')
router.register(r'facility-verifications', views.FacilityRoleVerificationViewSet, basename='facility-verification')

# Healthcare Data Routes
router.register(r'patients', views.PatientViewSet, basename='patient')
router.register(r'medical-records', views.MedicalRecordViewSet, basename='medical-record')
router.register(r'health-metrics', views.HealthMetricViewSet, basename='health-metric')
router.register(r'appointments', views.AppointmentViewSet, basename='appointment')
router.register(r'prescriptions', views.PrescriptionViewSet, basename='prescription')
router.register(r'emergency-contacts', views.EmergencyContactViewSet, basename='emergency-contact')
router.register(r'emergency-plans', views.EmergencyPlanViewSet, basename='emergency-plan')
router.register(r'symptom-logs', views.SymptomLogViewSet, basename='symptom-log')

urlpatterns = [
    # Router URLs
    path('', include(router.urls)),
    
    # AI Health Analysis
    path('analyze-symptoms/', views.analyze_symptoms, name='analyze-symptoms'),
    path('health-recommendations/', views.get_health_recommendations, name='health-recommendations'),
    path('medication-interactions/', views.check_medication_interactions, name='medication-interactions'),
    
    # Emergency Access
    path('emergency-access/<str:patient_id>/', views.emergency_access, name='emergency-access'),
    
    # Fayda ID Emergency Access
    path('validate-fayda-id/', views.validate_fayda_id, name='validate-fayda-id'),
    path('emergency-access-by-fayda/<str:fayda_id>/', views.emergency_access_by_fayda, name='emergency-access-by-fayda'),
    path('parse-fayda-qr/', views.parse_fayda_qr, name='parse-fayda-qr'),
    
    # Provider Functions
    path('verify-prescription/', views.verify_prescription, name='verify-prescription'),
    path('provider/dashboard-stats/', views.provider_dashboard_stats, name='provider-dashboard-stats'),
    path('provider/patient-search/', views.provider_patient_search, name='provider-patient-search'),
    path('provider/recent-patients/', views.provider_recent_patients, name='provider-recent-patients'),
    path('provider/today-schedule/', views.provider_today_schedule, name='provider-today-schedule'),
    path('provider/patients/', views.provider_facility_patients, name='provider-facility-patients'),
    
    # Lab Results
    path('create-lab-result/', views.create_lab_result, name='create-lab-result'),
    path('pending-lab-results/', views.pending_lab_results, name='pending-lab-results'),
    
    # Visit Records
    path('create-visit-record/', views.create_visit_record, name='create-visit-record'),
    path('provider/visit-records/', views.provider_visit_records, name='provider-visit-records'),
    path('patient-details/<str:identifier>/', views.get_patient_details_by_identifier, name='get-patient-details-by-identifier'),
] 