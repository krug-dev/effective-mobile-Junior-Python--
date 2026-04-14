import jwt
from datetime import datetime, timezone
from django.conf import settings
from rest_framework import authentication, exceptions

from .models import User, Session


class JWTAuthentication(authentication.BaseAuthentication):
    """Кастомная JWT аутентификация"""

    keyword = 'Bearer'

    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return None

        try:
            keyword, token = auth_header.split(' ')
            if keyword != self.keyword:
                return None
        except ValueError:
            return None

        return self.authenticate_token(token, request)

    def authenticate_token(self, token, request):
        try:
            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        except jwt.ExpiredSignatureError:
            raise exceptions.AuthenticationFailed('Токен истек')
        except jwt.InvalidTokenError:
            raise exceptions.AuthenticationFailed('Неверный токен')

        user_id = payload.get('user_id')
        if not user_id:
            raise exceptions.AuthenticationFailed('Неверный токен')

        try:
            user = User.objects.get(id=user_id, is_active=True)
        except User.DoesNotExist:
            raise exceptions.AuthenticationFailed('Пользователь не найден')

        session = Session.objects.filter(token=token, is_active=True, expires_at__gt=datetime.now(timezone.utc)).first()
        if not session:
            raise exceptions.AuthenticationFailed('Сессия истекла или недействительна')

        return (user, token)


def generate_token(user_id, email):
    """Генерация JWT токена"""
    now = datetime.now(timezone.utc)
    exp = now + settings.JWT_EXPIRATION

    payload = {
        'user_id': user_id,
        'email': email,
        'iat': now,
        'exp': exp,
    }

    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return token, exp


def create_session(user):
    """Создание сессии для пользователя"""
    import uuid

    token, expires_at = generate_token(user.id, user.email)

    session = Session.objects.create(
        user=user,
        token=token,
        expires_at=expires_at,
        is_active=True
    )

    return session