from django.contrib.auth.models import AnonymousUser
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone

from users.models import User, Session


class AuthorizationMiddleware(MiddlewareMixin):
    """
    Middleware для аутентификации пользователей на основе JWT токенов.
    Устанавливает request.user для всех запросов.
    """
    PUBLIC_PATHS = [
        '/api/auth/register/',
        '/api/auth/login/',
        '/admin/',
    ]

    def _get_user_from_token(self, token):
        """Получение пользователя из JWT токена"""
        from users.utils import get_user_from_token
        return get_user_from_token(token)

    def process_request(self, request):
        """Обработка входящего запроса"""
        if any(request.path.startswith(path) for path in self.PUBLIC_PATHS):
            return None

        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return None

        token = auth_header.split(' ')[1]
        user = self._get_user_from_token(token)

        if user and user.is_active:
            request._custom_user = user

        return None

    def process_view(self, request, view_func, view_args, view_kwargs):
        """Обработка view перед выполнением"""
        if any(request.path.startswith(path) for path in self.PUBLIC_PATHS):
            return None

        if hasattr(request, '_custom_user'):
            request.user = request._custom_user
            delattr(request, '_custom_user')
            return None

        if not hasattr(request, 'user') or isinstance(request.user, AnonymousUser):
            return JsonResponse({'error': 'Требуется аутентификация'}, status=401)

        return None
