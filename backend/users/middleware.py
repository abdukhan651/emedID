import time
from django.utils.deprecation import MiddlewareMixin
from .services import AuditService

class AuditMiddleware(MiddlewareMixin):
    """Middleware to automatically log audit events"""
    
    def __init__(self, get_response=None):
        super().__init__(get_response)
        self.get_response = get_response
    
    def process_request(self, request):
        """Process request and start timing"""
        # Start timing
        request.start_time = time.time()
        
        # Skip logging for certain paths
        if self._should_skip_logging(request.path):
            return None
        
        return None
    
    def process_response(self, request, response):
        """Process response and log audit event"""
        # Skip logging for certain paths
        if self._should_skip_logging(request.path):
            return response
        
        # Calculate request duration
        duration = None
        if hasattr(request, 'start_time'):
            duration = time.time() - request.start_time
        
        # Determine if this is an authenticated request
        user = getattr(request, 'user', None)
        if user and user.is_authenticated:
            # Log the audit event
            self._log_audit_event(request, response, user, duration)
        
        return response
    
    def process_exception(self, request, exception):
        """Process exceptions and log them"""
        user = getattr(request, 'user', None)
        if user and user.is_authenticated:
            # Log the exception as a security event
            AuditService.log_audit_event(
                user=user,
                action='security_alert',
                severity='high',
                description=f'Exception occurred: {str(exception)}',
                request=request,
                metadata={'exception_type': type(exception).__name__}
            )
    
    def _should_skip_logging(self, path):
        """Check if logging should be skipped for this path"""
        skip_paths = [
            '/static/',
            '/media/',
            '/admin/jsi18n/',
            '/favicon.ico',
            '/health/',
            '/metrics/',
        ]
        
        return any(path.startswith(skip_path) for skip_path in skip_paths)
    
    def _log_audit_event(self, request, response, user, duration):
        """Log audit event based on request/response"""
        # Determine action based on request method and path
        action = self._determine_action(request)
        
        # Determine severity based on response status
        severity = self._determine_severity(response.status_code)
        
        # Get resource information
        resource_type, resource_id, resource_name = self._extract_resource_info(request)
        
        # Create description
        description = f"{request.method} {request.path} - Status: {response.status_code}"
        if duration:
            description += f" - Duration: {duration:.2f}s"
        
        # Log the audit event
        AuditService.log_audit_event(
            user=user,
            action=action,
            severity=severity,
            resource_type=resource_type,
            resource_id=resource_id,
            resource_name=resource_name,
            description=description,
            request=request,
            response=response,
            metadata={
                'duration': duration,
                'content_type': response.get('Content-Type', ''),
                'content_length': response.get('Content-Length', ''),
            }
        )
    
    def _determine_action(self, request):
        """Determine audit action based on request"""
        method = request.method.upper()
        path = request.path.lower()
        
        # Authentication actions
        if '/auth/' in path or '/login' in path:
            return 'login'
        elif '/logout' in path:
            return 'logout'
        elif '/register' in path:
            return 'register'
        
        # CRUD actions based on HTTP method
        if method == 'GET':
            return 'read'
        elif method == 'POST':
            return 'create'
        elif method == 'PUT' or method == 'PATCH':
            return 'update'
        elif method == 'DELETE':
            return 'delete'
        
        return 'read'  # Default
    
    def _determine_severity(self, status_code):
        """Determine severity based on response status code"""
        if status_code >= 500:
            return 'critical'
        elif status_code >= 400:
            return 'high'
        elif status_code >= 300:
            return 'medium'
        else:
            return 'low'
    
    def _extract_resource_info(self, request):
        """Extract resource information from request path"""
        path = request.path.lower()
        
        # Extract resource type and ID from URL patterns
        if '/api/healthcare/patients/' in path:
            return 'patient_record', self._extract_id_from_path(path), 'Patient Record'
        elif '/api/healthcare/medical-records/' in path:
            return 'medical_record', self._extract_id_from_path(path), 'Medical Record'
        elif '/api/healthcare/appointments/' in path:
            return 'appointment', self._extract_id_from_path(path), 'Appointment'
        elif '/api/healthcare/prescriptions/' in path:
            return 'prescription', self._extract_id_from_path(path), 'Prescription'
        elif '/api/users/' in path:
            return 'user_management', self._extract_id_from_path(path), 'User Management'
        elif '/api/healthcare/' in path:
            return 'healthcare_data', None, 'Healthcare Data'
        elif '/admin/' in path:
            return 'admin_interface', None, 'Admin Interface'
        elif '/api/' in path:
            return 'api_endpoint', None, 'API Endpoint'
        elif path == '/' or path == '':
            return 'home_page', None, 'Home Page'
        
        # Default fallback for any other path
        return 'web_page', None, 'Web Page'
    
    def _extract_id_from_path(self, path):
        """Extract ID from URL path"""
        parts = path.split('/')
        for i, part in enumerate(parts):
            if part.isdigit():
                return part
        return None

class DataAccessMiddleware(MiddlewareMixin):
    """Middleware to log data access for HIPAA compliance"""
    
    def process_request(self, request):
        """Process request for data access logging"""
        # Skip for non-authenticated users
        user = getattr(request, 'user', None)
        if not user or not user.is_authenticated:
            return None
        
        # Skip for non-data access paths
        if not self._is_data_access_path(request.path):
            return None
        
        # Store request info for later logging
        request.data_access_info = {
            'user': user,
            'path': request.path,
            'method': request.method,
            'start_time': time.time(),
        }
        
        return None
    
    def process_response(self, request, response):
        """Process response for data access logging"""
        # Check if we have data access info
        if not hasattr(request, 'data_access_info'):
            return response
        
        # Calculate duration
        duration = time.time() - request.data_access_info['start_time']
        
        # Log data access
        self._log_data_access(request, response, duration)
        
        return response
    
    def _is_data_access_path(self, path):
        """Check if path is for data access"""
        data_access_paths = [
            '/api/healthcare/patients/',
            '/api/healthcare/medical-records/',
            '/api/healthcare/appointments/',
            '/api/healthcare/prescriptions/',
            '/api/healthcare/lab-results/',
            '/api/healthcare/vital-signs/',
            '/api/healthcare/emergency-plans/',
        ]
        
        return any(data_path in path.lower() for data_path in data_access_paths)
    
    def _log_data_access(self, request, response, duration):
        """Log data access event"""
        user = request.data_access_info['user']
        path = request.data_access_info['path']
        method = request.data_access_info['method']
        
        # Determine access type
        access_type = 'view' if method == 'GET' else 'modify'
        
        # Determine data type
        data_type = self._determine_data_type(path)
        
        # Extract patient information if available
        patient_id = None
        patient_name = None
        
        # Try to extract from URL parameters or request data
        if 'patients' in path:
            patient_id = self._extract_id_from_path(path)
        
        # Log the data access
        AuditService.log_data_access(
            user=user,
            access_type=access_type,
            data_type=data_type,
            patient_id=patient_id,
            patient_name=patient_name,
            resource_id=self._extract_id_from_path(path),
            resource_summary=f"{method} {path}",
            purpose='treatment',  # Default purpose
            request=request,
            session_id=getattr(request, 'session', {}).get('session_key', ''),
        )
    
    def _determine_data_type(self, path):
        """Determine data type from path"""
        path_lower = path.lower()
        
        if 'patients' in path_lower:
            return 'patient_record'
        elif 'medical-records' in path_lower:
            return 'medical_record'
        elif 'appointments' in path_lower:
            return 'appointment'
        elif 'prescriptions' in path_lower:
            return 'prescription'
        elif 'lab-results' in path_lower:
            return 'lab_result'
        elif 'vital-signs' in path_lower:
            return 'vital_sign'
        elif 'emergency-plans' in path_lower:
            return 'emergency_plan'
        
        return 'patient_record'  # Default
    
    def _extract_id_from_path(self, path):
        """Extract ID from URL path"""
        parts = path.split('/')
        for i, part in enumerate(parts):
            if part.isdigit():
                return part
        return None

class SecurityMiddleware(MiddlewareMixin):
    """Middleware for security monitoring and alerts"""
    
    def process_request(self, request):
        """Process request for security monitoring"""
        user = getattr(request, 'user', None)
        
        # Check for suspicious activity
        if user and user.is_authenticated:
            self._check_suspicious_activity(request, user)
        
        return None
    
    def _check_suspicious_activity(self, request, user):
        """Check for suspicious activity patterns"""
        # Check for rapid requests (potential DoS)
        if self._is_rapid_request(request, user):
            AuditService.log_audit_event(
                user=user,
                action='suspicious_activity',
                severity='high',
                description='Rapid request pattern detected',
                request=request,
                metadata={'activity_type': 'rapid_requests'}
            )
        
        # Check for unusual access patterns
        if self._is_unusual_access(request, user):
            AuditService.log_audit_event(
                user=user,
                action='suspicious_activity',
                severity='medium',
                description='Unusual access pattern detected',
                request=request,
                metadata={'activity_type': 'unusual_access'}
            )
    
    def _is_rapid_request(self, request, user):
        """Check if user is making rapid requests"""
        # This would typically use Redis or similar for rate limiting
        # For now, we'll implement a simple check
        return False  # Placeholder
    
    def _is_unusual_access(self, request, user):
        """Check if user is accessing unusual resources"""
        # This would check against user's normal access patterns
        # For now, we'll implement a simple check
        return False  # Placeholder 