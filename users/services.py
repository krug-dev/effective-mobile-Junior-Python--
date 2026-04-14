import bcrypt
from datetime import datetime, timezone
from .models import User, AccessRule


def hash_password(password: str) -> str:
    """Хеширование пароля с bcrypt"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password(password: str, hashed: str) -> bool:
    """Проверка пароля"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


def get_user_permissions(user: User) -> dict:
    """Получение прав пользователя"""
    if not user or not user.is_active:
        return {}

    if user.role and user.role.is_admin:
        role_perms = AccessRule.objects.filter(role=user.role).select_related('element')
        perms = {}
        for rule in role_perms:
            element_code = rule.element.code
            perms[element_code] = {
                'can_read': rule.can_read or rule.can_read_all,
                'can_read_all': rule.can_read_all,
                'can_create': rule.can_create,
                'can_update': rule.can_update or rule.can_update_all,
                'can_update_all': rule.can_update_all,
                'can_delete': rule.can_delete or rule.can_delete_all,
                'can_delete_all': rule.can_delete_all,
            }
        return perms

    if user.role:
        role_perms = AccessRule.objects.filter(role=user.role).select_related('element')
        perms = {}
        for rule in role_perms:
            element_code = rule.element.code
            perms[element_code] = {
                'can_read': rule.can_read or rule.can_read_all,
                'can_read_all': rule.can_read_all,
                'can_create': rule.can_create,
                'can_update': rule.can_update or rule.can_update_all,
                'can_update_all': rule.can_update_all,
                'can_delete': rule.can_delete or rule.can_delete_all,
                'can_delete_all': rule.can_delete_all,
            }
        return perms

    return {}


def check_permission(user: User, element_code: str, action: str) -> bool:
    """Проверка конкретного права доступа"""
    perms = get_user_permissions(user)
    element_perms = perms.get(element_code, {})
    return element_perms.get(action, False)