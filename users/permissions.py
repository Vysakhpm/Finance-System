from rest_framework.permissions import BasePermission

class IsAdmin(BasePermission):
    """
    Allows access only to Admin users.
    """
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 'Admin'
        )

class IsAnalyst(BasePermission):
    """
    Allows access to Analyst and Admin users.
    """
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.role in ['Admin', 'Analyst']
        )

class IsViewer(BasePermission):
    """
    Allows access to Viewer, Analyst, and Admin users.
    """
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.role in ['Admin', 'Analyst', 'Viewer']
        )
