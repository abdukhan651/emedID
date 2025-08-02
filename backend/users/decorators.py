from functools import wraps
from django.http import JsonResponse
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import BasePermission
from .services import AuditService

def require_permission(permission_code):
    """Decorator to require a specific permission"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return JsonResponse({'error': 'Authentication required'}, status=403)
            
            if not request.user.has_permission(permission_code):
                return JsonResponse({'error': f'Permission denied: {permission_code}'}, status=403)
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator

def require_role(role):
    """Decorator to require a specific role"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            print(f"🔍 DEBUG: Checking role '{role}' for user {request.user.username}")
            
            if not request.user.is_authenticated:
                return JsonResponse({'error': 'Authentication required'}, status=403)
            
            # Check if user has the role assigned
            if not request.user.has_role(role):
                print(f"❌ DEBUG: User {request.user.username} does not have role '{role}'")
                return JsonResponse({'error': f'Role required: {role}'}, status=403)
            
            # Check if this is the currently active role in JWT token or session
            current_role = None
            
            # Try to get role from JWT token first
            if hasattr(request, 'auth') and request.auth:
                current_role = request.auth.get('current_role')
                print(f"🔍 DEBUG: User {request.user.username} - Required role: {role}, Current JWT role: {current_role}")
            
            # Fallback to session if JWT doesn't have role
            if not current_role:
                current_role = request.session.get('current_role')
                print(f"🔍 DEBUG: User {request.user.username} - Required role: {role}, Current session role: {current_role}")
            
            if current_role != role:
                print(f"❌ DEBUG: Role mismatch - Required: {role}, Current: {current_role}")
                return JsonResponse({'error': f'Role required: {role}'}, status=403)
            print(f"✅ DEBUG: Role check passed - User has {role} role active")
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator

def require_any_role(*roles):
    """Decorator to require any of the specified roles"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return JsonResponse({'error': 'Authentication required'}, status=403)
            
            # Check if user has any of the roles assigned
            has_any_role = any(request.user.has_role(role) for role in roles)
            if not has_any_role:
                return JsonResponse({'error': f'One of these roles required: {", ".join(roles)}'}, status=403)
            
            # Check if current session role is one of the required roles
            current_role = request.session.get('current_role')
            if current_role not in roles:
                return JsonResponse({'error': f'One of these roles required: {", ".join(roles)}'}, status=403)
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator

def require_resource_access(resource_type, resource_id_param='id', action='read'):
    """Decorator to require access to a specific resource"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return JsonResponse({'error': 'Authentication required'}, status=403)
            
            resource_id = kwargs.get(resource_id_param)
            if not request.user.can_access_resource(resource_type, resource_id, action):
                return JsonResponse({'error': f'Access denied to {resource_type}'}, status=403)
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator

# DRF Permission Classes
class HasPermission(BasePermission):
    """DRF permission class to check for specific permission"""
    
    def __init__(self, permission_code):
        self.permission_code = permission_code
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.has_permission(self.permission_code)

class HasRole(BasePermission):
    """DRF permission class to check for specific role"""
    
    def __init__(self, role):
        self.role = role
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Check if user has the role assigned
        if not request.user.has_role(self.role):
            return False
        
        # Check if this is the currently active role in JWT token or session
        current_role = None
        
        # Try to get role from JWT token first
        if hasattr(request, 'auth') and request.auth:
            current_role = request.auth.get('current_role')
        
        # Fallback to session if JWT doesn't have role
        if not current_role:
            current_role = request.session.get('current_role')
        
        return current_role == self.role

class HasAnyRole(BasePermission):
    """DRF permission class to check for any of specified roles"""
    
    def __init__(self, *roles):
        self.roles = roles
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Check if user has any of the roles assigned
        has_any_role = any(request.user.has_role(role) for role in self.roles)
        if not has_any_role:
            return False
        
        # Check if current session role is one of the required roles
        current_role = None
        
        # Try to get role from JWT token first
        if hasattr(request, 'auth') and request.auth:
            current_role = request.auth.get('current_role')
        
        # Fallback to session if JWT doesn't have role
        if not current_role:
            current_role = request.session.get('current_role')
        
        return current_role in self.roles

class CanAccessResource(BasePermission):
    """DRF permission class to check resource access"""
    
    def __init__(self, resource_type, resource_id_param='id', action='read'):
        self.resource_type = resource_type
        self.resource_id_param = resource_id_param
        self.action = action
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Get resource ID from URL parameters
        resource_id = view.kwargs.get(self.resource_id_param)
        return request.user.can_access_resource(self.resource_type, resource_id, self.action)

class IsVerifiedRole(BasePermission):
    """DRF permission class to check if user has verified role"""
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Check if user has any verified role
        user_roles = request.user.get_roles()
        return any(role.is_verified for role in user_roles)

# Permission mixins for DRF viewsets
class PermissionMixin:
    """Mixin to add permission checking to DRF viewsets"""
    
    def check_permission(self, permission_code):
        """Check if user has specific permission"""
        return self.request.user.has_permission(permission_code)
    
    def check_role(self, role):
        """Check if user has specific role"""
        return self.request.user.has_role(role)
    
    def check_resource_access(self, resource_type, resource_id=None, action='read'):
        """Check if user can access specific resource"""
        return self.request.user.can_access_resource(resource_type, resource_id, action)
    
    def get_queryset(self):
        """Filter queryset based on user permissions"""
        queryset = super().get_queryset()
        
        # Apply resource-specific filtering
        if hasattr(self, 'resource_type'):
            if self.resource_type == 'patient_record':
                if self.request.user.has_role('patient'):
                    # Patients can only see their own records
                    queryset = queryset.filter(user=self.request.user)
                elif not self.request.user.has_role('admin'):
                    # Non-admins need specific access
                    pass  # Add specific filtering logic
            
            elif self.resource_type == 'medical_record':
                if self.request.user.has_role('patient'):
                    # Patients can only see their own records
                    queryset = queryset.filter(patient__user=self.request.user)
                elif not self.request.user.has_role('admin'):
                    # Non-admins can see records they created or are assigned to
                    queryset = queryset.filter(
                        models.Q(created_by=self.request.user) |
                        models.Q(patient__user=self.request.user)
                    )
        
        return queryset

# Utility functions
def get_user_permissions_summary(user):
    """Get a summary of user permissions for API responses"""
    from .services import PermissionService
    return PermissionService.get_user_permissions_summary(user)

def check_permission_for_resource(user, resource_type, resource_id, action='read'):
    """Check if user has permission for a specific resource"""
    return user.can_access_resource(resource_type, resource_id, action)

def get_accessible_resources(user, resource_type):
    """Get list of resources user can access"""
    # This would be implemented based on the specific resource type
    # For now, return a simple check
    if user.has_permission(f"{resource_type}_read"):
        return True
    return False

# Audit logging decorators
def audit_log(action, severity='low', resource_type=None, resource_id_param='id', description=None):
    """Decorator to log audit events for specific actions"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Execute the view function
            response = view_func(request, *args, **kwargs)
            
            # Handle both function-based views and ViewSet methods
            if hasattr(request, 'user') and request.user.is_authenticated:
                # Function-based view
                user = request.user
                actual_request = request
            elif hasattr(request, 'request') and hasattr(request.request, 'user') and request.request.user.is_authenticated:
                # ViewSet method
                user = request.request.user
                actual_request = request.request
            else:
                return response
            
            # Log the audit event
            resource_id = kwargs.get(resource_id_param) if resource_id_param else None
            
            AuditService.log_audit_event(
                user=user,
                action=action,
                severity=severity,
                resource_type=resource_type,
                resource_id=resource_id,
                description=description or f"{action} action performed",
                request=actual_request,
                response=response,
            )
            
            return response
        return wrapper
    return decorator

def audit_data_access(data_type, access_type='view', patient_id_param=None, purpose='treatment'):
    """Decorator to log data access for HIPAA compliance"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Execute the view function
            response = view_func(request, *args, **kwargs)
            
            # Handle both function-based views and ViewSet methods
            if hasattr(request, 'user') and request.user.is_authenticated:
                # Function-based view
                user = request.user
                actual_request = request
            elif hasattr(request, 'request') and hasattr(request.request, 'user') and request.request.user.is_authenticated:
                # ViewSet method
                user = request.request.user
                actual_request = request.request
            else:
                return response
            
            # Log data access
            patient_id = kwargs.get(patient_id_param) if patient_id_param else None
            
            AuditService.log_data_access(
                user=user,
                access_type=access_type,
                data_type=data_type,
                patient_id=patient_id,
                resource_id=kwargs.get('id'),
                resource_summary=f"{actual_request.method} {actual_request.path}",
                purpose=purpose,
                request=actual_request,
            )
            
            return response
        return wrapper
    return decorator

def audit_consent(consent_type, consent_action='granted'):
    """Decorator to log consent events"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Execute the view function
            response = view_func(request, *args, **kwargs)
            
            # Handle both function-based views and ViewSet methods
            if hasattr(request, 'user') and request.user.is_authenticated:
                # Function-based view
                user = request.user
                actual_request = request
            elif hasattr(request, 'request') and hasattr(request.request, 'user') and request.request.user.is_authenticated:
                # ViewSet method
                user = request.request.user
                actual_request = request.request
            else:
                return response
            
            # Log consent event
            AuditService.log_consent(
                user=user,
                consent_type=consent_type,
                consent_action=consent_action,
                consent_id=kwargs.get('consent_id'),
                patient_id=kwargs.get('patient_id'),
                consent_text=actual_request.data.get('consent_text', ''),
                request=actual_request,
            )
            
            return response
        return wrapper
    return decorator 