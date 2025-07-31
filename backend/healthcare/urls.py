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
    
    # Audit Logs (Admin only)
    path('audit/logs/', views.audit_logs, name='audit-logs'),
] 