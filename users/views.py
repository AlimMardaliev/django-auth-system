from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import User, Session
from .serializers import (
    UserRegistrationSerializer,
    UserProfileSerializer,
    UserUpdateSerializer,
    LoginSerializer
)
from .utils import get_user_from_request


@api_view(['POST'])
def register(request):
    """Регистрация нового пользователя"""
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response({
            'message': 'Пользователь успешно зарегистрирован',
            'user_id': user.id
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def login(request):
    """Вход в систему"""
    serializer = LoginSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    email = serializer.validated_data['email']
    password = serializer.validated_data['password']

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({'error': 'Неверный email или пароль'}, status=status.HTTP_401_UNAUTHORIZED)

    if not user.is_active:
        return Response({'error': 'Аккаунт деактивирован'}, status=status.HTTP_401_UNAUTHORIZED)

    if not user.check_password(password):
        return Response({'error': 'Неверный email или пароль'}, status=status.HTTP_401_UNAUTHORIZED)

    token = user.generate_token()
    expires_at = timezone.now() + timedelta(hours=settings.JWT_EXPIRATION_HOURS)
    session = Session.objects.create(
        user=user,
        token=token,
        expires_at=expires_at
    )

    return Response({
        'message': 'Успешный вход в систему',
        'token': token,
        'user': UserProfileSerializer(user).data
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
def logout(request):
    """Выход из системы"""
    user = get_user_from_request(request)
    if not user:
        return Response({'error': 'Пользователь не авторизован'}, status=status.HTTP_401_UNAUTHORIZED)

    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        token = auth_header.split(' ')[1]
        try:
            session = Session.objects.get(token=token, is_active=True)
            session.is_active = False
            session.save()
            return Response({'message': 'Успешный выход из системы'}, status=status.HTTP_200_OK)
        except Session.DoesNotExist:
            pass

    return Response({'error': 'Сессия не найдена'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def profile(request):
    """Получение профиля текущего пользователя"""
    user = get_user_from_request(request)
    if not user:
        return Response({'error': 'Пользователь не авторизован'}, status=status.HTTP_401_UNAUTHORIZED)

    serializer = UserProfileSerializer(user)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['PUT', 'PATCH'])
def update_profile(request):
    """Обновление профиля пользователя"""
    user = get_user_from_request(request)
    if not user:
        return Response({'error': 'Пользователь не авторизован'}, status=status.HTTP_401_UNAUTHORIZED)

    serializer = UserUpdateSerializer(user, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response({
            'message': 'Профиль успешно обновлен',
            'user': UserProfileSerializer(user).data
        }, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
def delete_account(request):
    """Мягкое удаление аккаунта пользователя"""
    user = get_user_from_request(request)
    if not user:
        return Response({'error': 'Пользователь не авторизован'}, status=status.HTTP_401_UNAUTHORIZED)

    user.is_active = False
    user.save()
    Session.objects.filter(user=user, is_active=True).update(is_active=False)

    return Response({'message': 'Аккаунт успешно удален'}, status=status.HTTP_200_OK)
