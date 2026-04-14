from rest_framework.views import exception_handler
from rest_framework import status


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        if response.status_code == 401:
            response.data['error'] = 'Требуется аутентификация'
            response.data['code'] = 'unauthorized'
        elif response.status_code == 403:
            response.data['error'] = 'Доступ запрещен'
            response.data['code'] = 'forbidden'
        elif response.status_code == 404:
            response.data['error'] = 'Ресурс не найден'
            response.data['code'] = 'not_found'

    return response