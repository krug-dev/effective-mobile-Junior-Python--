from .authentication import JWTAuthentication


class AuthMiddleware:
    """Middleware для установки пользователя в request"""

    def __init__(self, get_response):
        self.get_response = get_response
        self.authenticator = JWTAuthentication()

    def __call__(self, request):
        request.user = None

        auth_result = self.authenticator.authenticate(request)
        if auth_result is not None:
            user, token = auth_result
            request.user = user
            request.auth_token = token

        response = self.get_response(request)
        return response