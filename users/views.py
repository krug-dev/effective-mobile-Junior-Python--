from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db.models import F
from datetime import datetime, timezone

from .models import (
    User, Session, Role, BusinessElement, AccessRule,
    UserBusinessObject
)
from .services import hash_password, verify_password, check_permission
from .authentication import create_session
from .permissions import IsAuthenticated, IsAdmin, has_access


@api_view(['POST'])
def register(request):
    """Регистрация пользователя"""
    data = request.data

    required = ['email', 'password', 'password_confirm']
    for field in required:
        if field not in data:
            return Response({'error': f'Поле {field} обязательно'}, status=status.HTTP_400_BAD_REQUEST)

    if data['password'] != data['password_confirm']:
        return Response({'error': 'Пароли не совпадают'}, status=status.HTTP_400_BAD_REQUEST)

    if User.objects.filter(email=data['email']).exists():
        return Response({'error': 'Email уже зарегистрирован'}, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.create(
        email=data['email'],
        first_name=data.get('first_name', ''),
        last_name=data.get('last_name', ''),
        patronymic=data.get('patronymic', ''),
        role_id=data.get('role_id', 3),
    )
    user.set_password(data['password'])
    user.save()

    return Response({
        'message': 'Пользователь зарегистрирован',
        'user_id': user.id,
        'email': user.email
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def login(request):
    """Вход пользователя"""
    data = request.data

    if 'email' not in data or 'password' not in data:
        return Response({'error': 'Email и пароль обязательны'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = User.objects.get(email=data['email'])
    except User.DoesNotExist:
        return Response({'error': 'Неверные учетные данные'}, status=status.HTTP_401_UNAUTHORIZED)

    if not user.is_active:
        return Response({'error': 'Аккаунт деактивирован'}, status=status.HTTP_401_UNAUTHORIZED)

    if not user.check_password(data['password']):
        return Response({'error': 'Неверные учетные данные'}, status=status.HTTP_401_UNAUTHORIZED)

    session = create_session(user)

    return Response({
        'message': 'Вход выполнен',
        'token': session.token,
        'expires_at': session.expires_at,
        'user': {
            'id': user.id,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'role': user.role.name if user.role else None
        }
    })


@api_view(['POST'])
@IsAuthenticated.as_view()
def logout(request):
    """Выход пользователя"""
    token = getattr(request, 'auth_token', None)
    if token:
        Session.objects.filter(token=token).update(is_active=False)

    return Response({'message': 'Выход выполнен'})


@api_view(['GET', 'PUT'])
@IsAuthenticated.as_view()
def profile(request):
    """Получить/обновить профиль пользователя"""
    user = request.user

    if request.method == 'GET':
        return Response({
            'id': user.id,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'patronymic': user.patronymic,
            'role': user.role.name if user.role else None,
            'is_active': user.is_active,
            'created_at': user.created_at,
        })

    data = request.data

    if 'first_name' in data:
        user.first_name = data['first_name']
    if 'last_name' in data:
        user.last_name = data['last_name']
    if 'patronymic' in data:
        user.patronymic = data['patronymic']

    if 'password' in data:
        user.set_password(data['password'])

    user.save()
    return Response({'message': 'Профиль обновлен'})


@api_view(['DELETE'])
@IsAuthenticated.as_view()
def delete_account(request):
    """Удаление аккаунта (мягкое)"""
    user = request.user

    user.is_active = False
    user.save()

    Session.objects.filter(user=user).update(is_active=False)

    return Response({'message': 'Аккаунт удален'})


@api_view(['POST'])
@IsAuthenticated.as_view()
def refresh_token(request):
    """Обновление токена"""
    user = request.user

    Session.objects.filter(user=user, is_active=True).update(is_active=False)

    session = create_session(user)

    return Response({
        'token': session.token,
        'expires_at': session.expires_at,
    })


@api_view(['GET', 'POST'])
@IsAdmin.as_view()
def access_rules(request):
    """Получить/создать правила доступа"""
    if request.method == 'GET':
        rules = AccessRule.objects.select_related('role', 'element')
        data = []
        for rule in rules:
            data.append({
                'id': rule.id,
                'role': rule.role.name,
                'role_id': rule.role.id,
                'element': rule.element.name,
                'element_id': rule.element.id,
                'can_read': rule.can_read,
                'can_read_all': rule.can_read_all,
                'can_create': rule.can_create,
                'can_update': rule.can_update,
                'can_update_all': rule.can_update_all,
                'can_delete': rule.can_delete,
                'can_delete_all': rule.can_delete_all,
            })
        return Response(data)

    data = request.data
    required = ['role_id', 'element_id']
    for field in required:
        if field not in data:
            return Response({'error': f'Поле {field} обязательно'}, status=status.HTTP_400_BAD_REQUEST)

    rule, created = AccessRule.objects.update_or_create(
        role_id=data['role_id'],
        element_id=data['element_id'],
        defaults={
            'can_read': data.get('can_read', False),
            'can_read_all': data.get('can_read_all', False),
            'can_create': data.get('can_create', False),
            'can_update': data.get('can_update', False),
            'can_update_all': data.get('can_update_all', False),
            'can_delete': data.get('can_delete', False),
            'can_delete_all': data.get('can_delete_all', False),
        }
    )

    return Response({
        'message': 'Правило создано' if created else 'Правило обновлено',
        'id': rule.id
    }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


@api_view(['GET', 'POST'])
@IsAdmin.as_view()
def roles(request):
    """Управление ролями"""
    if request.method == 'GET':
        roles = Role.objects.all()
        return Response([{'id': r.id, 'name': r.name, 'code': r.code} for r in roles])

    data = request.data
    if 'name' not in data or 'code' not in data:
        return Response({'error': 'name и code обязательны'}, status=status.HTTP_400_BAD_REQUEST)

    role = Role.objects.create(
        name=data['name'],
        code=data['code'],
        description=data.get('description', ''),
        is_admin=data.get('is_admin', False)
    )
    return Response({'id': role.id, 'name': role.name}, status=status.HTTP_201_CREATED)


@api_view(['GET', 'POST'])
@IsAdmin.as_view()
def business_elements(request):
    """Управление бизнес-элементами"""
    if request.method == 'GET':
        elements = BusinessElement.objects.all()
        return Response([{'id': e.id, 'name': e.name, 'code': e.code} for e in elements])

    data = request.data
    if 'name' not in data or 'code' not in data:
        return Response({'error': 'name и code обязательны'}, status=status.HTTP_400_BAD_REQUEST)

    element = BusinessElement.objects.create(
        name=data['name'],
        code=data['code'],
        description=data.get('description', '')
    )
    return Response({'id': element.id, 'name': element.name}, status=status.HTTP_201_CREATED)