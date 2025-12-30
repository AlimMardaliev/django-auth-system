from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Role, BusinessElement, AccessRoleRule, UserRole
from .permissions import check_permission
from .serializers import (
    RoleSerializer,
    BusinessElementSerializer,
    AccessRoleRuleSerializer,
    AccessRoleRuleCreateUpdateSerializer,
    UserRoleSerializer
)


def is_admin(user):
    """Проверка прав администратора"""
    if not user or not user.is_active:
        return False
    return UserRole.objects.filter(user=user, role__name='admin').exists() or user.is_superuser


@api_view(['GET', 'POST'])
def roles_list(request):
    """Управление ролями"""
    if request.method == 'GET':
        roles = Role.objects.all()
        serializer = RoleSerializer(roles, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if not is_admin(request.user):
        return Response({'error': 'Доступ запрещен. Требуются права администратора'},
                       status=status.HTTP_403_FORBIDDEN)

    serializer = RoleSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
def role_detail(request, role_id):
    """Детали роли"""
    try:
        role = Role.objects.get(id=role_id)
    except Role.DoesNotExist:
        return Response({'error': 'Роль не найдена'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = RoleSerializer(role)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if not is_admin(request.user):
        return Response({'error': 'Доступ запрещен. Требуются права администратора'},
                       status=status.HTTP_403_FORBIDDEN)

    if request.method == 'PUT':
        serializer = RoleSerializer(role, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        role.delete()
        return Response({'message': 'Роль успешно удалена'}, status=status.HTTP_200_OK)


@api_view(['GET', 'POST'])
def business_elements_list(request):
    """Управление бизнес-элементами"""
    if request.method == 'GET':
        elements = BusinessElement.objects.all()
        serializer = BusinessElementSerializer(elements, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if not is_admin(request.user):
        return Response({'error': 'Доступ запрещен. Требуются права администратора'},
                       status=status.HTTP_403_FORBIDDEN)

    serializer = BusinessElementSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
def business_element_detail(request, element_id):
    """Детали бизнес-элемента"""
    try:
        element = BusinessElement.objects.get(id=element_id)
    except BusinessElement.DoesNotExist:
        return Response({'error': 'Бизнес-элемент не найден'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = BusinessElementSerializer(element)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if not is_admin(request.user):
        return Response({'error': 'Доступ запрещен. Требуются права администратора'},
                       status=status.HTTP_403_FORBIDDEN)

    if request.method == 'PUT':
        serializer = BusinessElementSerializer(element, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        element.delete()
        return Response({'message': 'Бизнес-элемент успешно удален'}, status=status.HTTP_200_OK)


@api_view(['GET', 'POST'])
def access_rules_list(request):
    """Управление правилами доступа"""
    if request.method == 'GET':
        rules = AccessRoleRule.objects.select_related('role', 'element').all()
        serializer = AccessRoleRuleSerializer(rules, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if not is_admin(request.user):
        return Response({'error': 'Доступ запрещен. Требуются права администратора'},
                       status=status.HTTP_403_FORBIDDEN)

    serializer = AccessRoleRuleCreateUpdateSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(AccessRoleRuleSerializer(serializer.instance).data,
                       status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
def access_rule_detail(request, rule_id):
    """Детали правила доступа"""
    try:
        rule = AccessRoleRule.objects.get(id=rule_id)
    except AccessRoleRule.DoesNotExist:
        return Response({'error': 'Правило доступа не найдено'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = AccessRoleRuleSerializer(rule)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if not is_admin(request.user):
        return Response({'error': 'Доступ запрещен. Требуются права администратора'},
                       status=status.HTTP_403_FORBIDDEN)

    if request.method == 'PUT':
        serializer = AccessRoleRuleCreateUpdateSerializer(rule, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(AccessRoleRuleSerializer(serializer.instance).data,
                           status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        rule.delete()
        return Response({'message': 'Правило доступа успешно удалено'}, status=status.HTTP_200_OK)


@api_view(['GET', 'POST'])
def user_roles_list(request):
    """Управление связями пользователь-роль"""
    if request.method == 'GET':
        user_roles = UserRole.objects.select_related('user', 'role').all()
        serializer = UserRoleSerializer(user_roles, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if not is_admin(request.user):
        return Response({'error': 'Доступ запрещен. Требуются права администратора'},
                       status=status.HTTP_403_FORBIDDEN)

    serializer = UserRoleSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
def user_role_delete(request, user_role_id):
    """Удаление связи пользователь-роль"""
    if not is_admin(request.user):
        return Response({'error': 'Доступ запрещен. Требуются права администратора'},
                       status=status.HTTP_403_FORBIDDEN)

    try:
        user_role = UserRole.objects.get(id=user_role_id)
        user_role.delete()
        return Response({'message': 'Связь пользователь-роль успешно удалена'},
                       status=status.HTTP_200_OK)
    except UserRole.DoesNotExist:
        return Response({'error': 'Связь пользователь-роль не найдена'},
                       status=status.HTTP_404_NOT_FOUND)
