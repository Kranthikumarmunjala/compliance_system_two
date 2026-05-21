from rest_framework import permissions
from workflow.models import User, UserRole

class RolePermission(permissions.BasePermission):
    def has_permission(self, request, view):
        user_id = request.headers.get('X-User-ID')
        if not user_id:
            return False
        try:
            user = User.objects.get(id=user_id)
            request.app_user = user
            return True
        except (User.DoesNotExist, ValueError):
            return False

class IsEmployee(RolePermission):
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        return request.app_user.role == UserRole.EMPLOYEE

class IsReviewer(RolePermission):
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        return request.app_user.role == UserRole.REVIEWER

class IsController(RolePermission):
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        return request.app_user.role == UserRole.CONTROLLER

class IsAnyRole(RolePermission):
    def has_permission(self, request, view):
        return super().has_permission(request, view)