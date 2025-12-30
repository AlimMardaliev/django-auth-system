"""
Утилиты для работы с пользователями и аутентификацией
"""
from django.contrib.auth.models import AnonymousUser
from django.utils import timezone

from .models import User, Session


def get_user_from_token(token):
    """
    Получение пользователя из JWT токена

    Args:
        token: JWT токен

    Returns:
        User объект или None
    """
    try:
        session = Session.objects.get(token=token, is_active=True)
        if timezone.now() > session.expires_at:
            return None
        return session.user
    except Session.DoesNotExist:
        payload = User.verify_token(token)
        if not payload:
            return None
        try:
            return User.objects.get(id=payload['user_id'], is_active=True)
        except User.DoesNotExist:
            return None


def get_user_from_request(request):
    """
    Получение пользователя из request на основе токена в заголовке Authorization

    Args:
        request: Django request объект

    Returns:
        User объект или None
    """
    if hasattr(request, 'user') and request.user and not isinstance(request.user, AnonymousUser):
        if isinstance(request.user, User):
            return request.user

    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return None

    token = auth_header.split(' ')[1]
    return get_user_from_token(token)
