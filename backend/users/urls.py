from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    # Existing URLs
    path('', views.get_users_list, name='get_users_list'),
    path('<int:user_id>/', views.get_user_detail, name='get_user_detail'),
    path('register/', views.UserRegistrationView.as_view(), name='user_registration'),
    path('profile/', views.UserProfileView.as_view(), name='user_profile'),
    
    # Fayda OIDC URLs
    path('fayda-login/', views.fayda_login, name='fayda_login'),
    path('fayda-authorize/', views.fayda_authorize, name='fayda_authorize'),
    path('fayda-callback/', views.fayda_callback, name='fayda_callback'),
    
    # Role management URLs
    path('roles/', views.get_user_roles, name='get_user_roles'),
    path('switch-role/', views.switch_role, name='switch_role'),
    path('assign-roles/', views.assign_roles, name='assign_roles'),
    path('current-role/', views.get_current_role, name='get_current_role'),
    
    # Verification URLs
    path('verification-requirements/', views.get_verification_requirements, name='get_verification_requirements'),
    path('request-role/', views.request_role, name='request_role'),
    path('verification-requests/', views.get_user_verification_requests, name='get_user_verification_requests'),
    path('verification-requests/<int:request_id>/', views.get_verification_request_detail, name='get_verification_request_detail'),
    path('verification-requests/<int:request_id>/upload/', views.upload_verification_document, name='upload_verification_document'),
    path('verification-requests/<int:request_id>/documents/<int:document_id>/', views.delete_verification_document, name='delete_verification_document'),
    path('verification-requests/<int:request_id>/cancel/', views.cancel_verification_request, name='cancel_verification_request'),
    path('pending-verifications/', views.get_pending_verification_requests, name='get_pending_verification_requests'),
    path('all-verification-requests/', views.get_all_verification_requests, name='get_all_verification_requests'),
    path('verification-requests/<int:request_id>/approve/', views.approve_verification_request, name='approve_verification_request'),
    path('verification-requests/<int:request_id>/reject/', views.reject_verification_request, name='reject_verification_request'),
    
    # Permission URLs
    path('permissions/', views.get_user_permissions, name='get_user_permissions'),
    path('check-permission/', views.check_permission, name='check_permission'),
    path('role-permissions/', views.get_role_permissions, name='get_role_permissions'),
    path('assign-role-permission/', views.assign_permission_to_role, name='assign_permission_to_role'),
    path('revoke-role-permission/', views.revoke_permission_from_role, name='revoke_permission_from_role'),
    path('assign-user-permission/', views.assign_permission_to_user, name='assign_permission_to_user'),
    path('revoke-user-permission/', views.revoke_permission_from_user, name='revoke_permission_from_user'),
    path('all-permissions/', views.get_all_permissions, name='get_all_permissions'),
    path('initialize-permissions/', views.initialize_permissions, name='initialize_permissions'),
    path('user-permissions/<int:user_id>/', views.get_user_permission_details, name='get_user_permission_details'),
    
    # Audit and compliance URLs
    path('audit-logs/', views.get_audit_logs, name='get_audit_logs'),
    path('data-access-logs/', views.get_data_access_logs, name='get_data_access_logs'),
    path('consent-logs/', views.get_consent_logs, name='get_consent_logs'),
    path('generate-compliance-report/', views.generate_compliance_report, name='generate_compliance_report'),
    path('compliance-reports/', views.get_compliance_reports, name='get_compliance_reports'),
    path('compliance-reports/<int:report_id>/', views.get_compliance_report_detail, name='get_compliance_report_detail'),
    path('compliance-reports/<int:report_id>/review/', views.review_compliance_report, name='review_compliance_report'),
    path('compliance-reports/<int:report_id>/approve/', views.approve_compliance_report, name='approve_compliance_report'),
    path('audit-summary/', views.get_audit_summary, name='get_audit_summary'),
    path('log-consent/', views.log_consent_activity, name='log_consent_activity'),
    
    # Registration URLs
    path('register-healthcare-provider/', views.register_healthcare_provider, name='register_healthcare_provider'),
    path('register-pharmacist/', views.register_pharmacist, name='register_pharmacist'),
    path('register-patient/', views.register_patient, name='register_patient'),
    path('register-admin/', views.register_system_admin, name='register_system_admin'),
    path('registration-status/', views.get_registration_status, name='get_registration_status'),
    path('auto-register-patient/', views.auto_register_patient_on_fayda_login, name='auto_register_patient_on_fayda_login'),
    
    # User management URLs
    path('create-user/', views.create_user, name='create_user'),
    path('update-user/<int:user_id>/', views.update_user, name='update_user'),
    path('delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
    path('bulk-activate-users/', views.bulk_activate_users, name='bulk_activate_users'),
    path('bulk-deactivate-users/', views.bulk_deactivate_users, name='bulk_deactivate_users'),
    path('bulk-delete-users/', views.bulk_delete_users, name='bulk_delete_users'),
    
    # Export URLs
    path('export-users/', views.export_users, name='export_users'),
    path('export-audit-logs/', views.export_audit_logs, name='export_audit_logs'),
    path('export-verifications/', views.export_verifications, name='export_verifications'),
    path('system-stats/', views.get_system_stats, name='get_system_stats'),
    path('export-system-stats/', views.export_system_stats, name='export_system_stats'),
    
    # Record Access
    path('records/request-access/', views.request_record_access, name='request_record_access'),

    # NEW AUTHENTICATION URLs
    
    # eMedID and PIN authentication
    path('emed-id-login/', views.emed_id_login, name='emed_id_login'),
    path('set-pin/', views.set_pin, name='set_pin'),
    path('change-pin/', views.change_pin, name='change_pin'),
    path('my-emed-id/', views.get_my_emed_id, name='get_my_emed_id'),
    
    # Token-based access
    path('generate-consent-token/', views.generate_consent_token, name='generate_consent_token'),
    path('use-access-token/', views.use_access_token, name='use_access_token'),
    
    # Emergency access
    path('create-emergency-access/', views.create_emergency_access, name='create_emergency_access'),
    path('end-emergency-access/', views.end_emergency_access, name='end_emergency_access'),
    
    # QR code access
    path('generate-qr-code/', views.generate_qr_code, name='generate_qr_code'),
    path('scan-qr-code/', views.scan_qr_code, name='scan_qr_code'),
    
    # Offline access
    path('create-offline-token/', views.create_offline_token, name='create_offline_token'),
    path('validate-offline-token/', views.validate_offline_token, name='validate_offline_token'),
    path('sync-offline-changes/', views.sync_offline_changes, name='sync_offline_changes'),
    
    # Test endpoints
    path('assign-test-doctor-role/', views.assign_test_doctor_role, name='assign_test_doctor_role'),
]
 