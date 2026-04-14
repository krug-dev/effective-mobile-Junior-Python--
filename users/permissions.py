from rest_framework.permissions import BasePermission
from .services import get_user_permissions


class IsAuthenticated(BasePermission):
    """Проверка аутентификации"""

    def has_permission(self, request, view):
        return request.user is not None and request.user.is_active


class IsAdmin(BasePermission):
    """Проверка роли администратора"""

    def has_permission(self, request, view):
        return request.user and request.user.role and request.user.role.is_admin


class HasAccess(BasePermission):
    """Кастомное разрешение на доступ к элементу"""

    def __init__(self, element_code, action):
        self.element_code = element_code
        self.action = action

    def has_permission(self, request, view):
        if not request.user or not request.user.is_active:
            return False

        perms = get_user_permissions(request.user)
        element_perms = perms.get(self.element_code, {})
        return element_perms.get(self.action, False)


def has_access(user, element_code: str, action: str, owner_id=None) -> bool:
    """Проверка доступа с учетом owner"""
    if not user or not user.is_active:
        return False

    perms = get_user_permissions(user)
    element_perms = perms.get(element_code, {})

    if action == 'read':
        if element_perms.get('can_read_all'):
            return True
        return element_perms.get('can_read', False)

    if action == 'create':
        return element_perms.get('can_create', False)

    if action == 'update':
        if element_perms.get('can_update_all'):
            return True
        if owner_id and user.id == owner_id:
            return element_perms.get('can_update', False)
        return False

    if action == 'delete':
        if element_perms.get('can_delete_all'):
            return True
        if owner_id and user.id == owner_id:
            return element_perms.get('can_delete', False)
        return False

    return False