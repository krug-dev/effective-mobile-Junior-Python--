from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

from .models import UserBusinessObject
from .permissions import IsAuthenticated, has_access


@api_view(['GET', 'POST'])
def business_objects_list(request):
    """Список бизнес-объектов (публичный/mock эндпоинт)"""
    data = request.data
    obj_type = request.query_params.get('type', 'order')

    if request.method == 'GET':
        objects = UserBusinessObject.objects.filter(object_type=obj_type)

        results = []
        for obj in objects:
            results.append({
                'id': obj.id,
                'name': obj.name,
                'description': obj.description,
                'object_type': obj.object_type,
                'owner_id': obj.owner_id,
                'created_at': obj.created_at,
                'updated_at': obj.updated_at,
            })

        return Response({
            'type': obj_type,
            'count': len(results),
            'objects': results
        })

    if not request.user or not request.user.is_active:
        return Response({'error': 'Требуется аутентификация'}, status=status.HTTP_401_UNAUTHORIZED)

    if not has_access(request.user, obj_type, 'create'):
        return Response({'error': 'Нет доступа к созданию'}, status=status.HTTP_403_FORBIDDEN)

    if 'name' not in data:
        return Response({'error': 'Поле name обязательно'}, status=status.HTTP_400_BAD_REQUEST)

    obj = UserBusinessObject.objects.create(
        owner=request.user,
        object_type=obj_type,
        name=data['name'],
        description=data.get('description', '')
    )

    return Response({
        'id': obj.id,
        'name': obj.name,
        'message': 'Объект создан'
    }, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PUT', 'DELETE'])
def business_object_detail(request, pk):
    """Детали/обновление/удаление бизнес-объекта"""
    try:
        obj = UserBusinessObject.objects.get(pk=pk)
    except UserBusinessObject.DoesNotExist:
        return Response({'error': 'Объект не найден'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        return Response({
            'id': obj.id,
            'name': obj.name,
            'description': obj.description,
            'object_type': obj.object_type,
            'owner_id': obj.owner_id,
            'created_at': obj.created_at,
            'updated_at': obj.updated_at,
        })

    if not request.user or not request.user.is_active:
        return Response({'error': 'Требуется аутентификация'}, status=status.HTTP_401_UNAUTHORIZED)

    if request.method == 'PUT':
        if not has_access(request.user, obj.object_type, 'update', owner_id=obj.owner_id):
            return Response({'error': 'Нет доступа к изменению'}, status=status.HTTP_403_FORBIDDEN)

        data = request.data
        if 'name' in data:
            obj.name = data['name']
        if 'description' in data:
            obj.description = data['description']
        obj.save()

        return Response({'message': 'Объект обновлен'})

    if request.method == 'DELETE':
        if not has_access(request.user, obj.object_type, 'delete', owner_id=obj.owner_id):
            return Response({'error': 'Нет доступа к удалению'}, status=status.HTTP_403_FORBIDDEN)

        obj.delete()
        return Response({'message': 'Объект удален'})


@api_view(['GET'])
def my_objects(request):
    """Мои объекты (созданные текущим пользователем)"""
    if not request.user or not request.user.is_active:
        return Response({'error': 'Требуется аутентификация'}, status=status.HTTP_401_UNAUTHORIZED)

    objects = UserBusinessObject.objects.filter(owner=request.user)

    results = []
    for obj in objects:
        results.append({
            'id': obj.id,
            'name': obj.name,
            'description': obj.description,
            'object_type': obj.object_type,
            'created_at': obj.created_at,
        })

    return Response({
        'count': len(results),
        'objects': results
    })


@api_view(['GET'])
def public_info(request):
    """Публичная информация (Mock эндпоинт)"""
    return Response({
        'app_name': 'Auth System Demo',
        'version': '1.0.0',
        'description': 'Демо система аутентификации и авторизации',
        'available_types': ['order', 'product', 'shop', 'client']
    })