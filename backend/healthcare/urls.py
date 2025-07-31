from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create router for ViewSets
router = DefaultRouter()
router.register(r'patients', views.PatientViewSet, basename='patient')
router.register(r'medical-records', views.MedicalRecordViewSet, basename='medical-record')
router.register(r'health-metrics', views.HealthMetricViewSet, basename='health-metric')
router.register(r'appointments', views.AppointmentViewSet, basename='appointment')
router.register(r'prescriptions', views.PrescriptionViewSet, basename='prescription')
router.register(r'emergency-contacts', views.EmergencyContactViewSet, basename='emergency-contact')
router.register(r'emergency-plans', views.EmergencyPlanViewSet, basename='emergency-plan')
router.register(r'symptom-logs', views.SymptomLogViewSet, basename='symptom-log')

urlpatterns = [
    # Include ViewSet URLs
    path('', include(router.urls)),
    
    # AI Health Analysis
    path('ai/analyze-symptoms/', views.analyze_symptoms, name='analyze-symptoms'),
    path('ai/health-recommendations/', views.get_health_recommendations, name='health-recommendations'),
    path('ai/medication-interactions/', views.check_medication_interactions, name='medication-interactions'),
    
    # Emergency Services
    path('emergency/access/<int:patient_id>/', views.emergency_access, name='emergency-access'),
    
    # Pharmacy Services
    path('pharmacy/verify-prescription/', views.verify_prescription, name='verify-prescription'),
    
    # Provider/Doctor Specific APIs
    path('providers/dashboard-stats/', views.provider_dashboard_stats, name='provider-dashboard-stats'),
    path('providers/patients/search/', views.provider_patient_search, name='provider-patient-search'),
    path('providers/recent-patients/', views.provider_recent_patients, name='provider-recent-patients'),
    path('providers/today-schedule/', views.provider_today_schedule, name='provider-today-schedule'),
    path('providers/visit-records/', views.provider_visit_records, name='provider-visit-records'),
    
    # Lab Results Management
    path('lab-results/', views.create_lab_result, name='create-lab-result'),
    path('lab-results/pending/', views.pending_lab_results, name='pending-lab-results'),
    
    # Visit Record Management
    path('visits/', views.create_visit_record, name='create-visit-record'),
    
    # Audit Logs (Admin only)
    path('audit/logs/', views.audit_logs, name='audit-logs'),
] 