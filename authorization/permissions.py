"""
Утилиты для проверки прав доступа пользователей к ресурсам
"""
from django.http import JsonResponse

from .models import AccessRoleRule, UserRole, BusinessElement


def check_permission(user, element_name, action, resource_owner_id=None):
    """
    Проверяет право пользователя на выполнение действия с ресурсом

    Args:
        user: Объект пользователя
        element_name: Название бизнес-элемента
        action: Действие (read, read_all, create, update, update_all, delete, delete_all)
        resource_owner_id: ID владельца ресурса (для проверки прав на свои объекты)

    Returns:
        tuple: (has_permission: bool, error_message: str)
    """
    from django.contrib.auth.models import AnonymousUser
    from users.models import User

    if not user or isinstance(user, AnonymousUser) or not isinstance(user, User) or not user.is_active:
        return False, "Пользователь не авторизован"

    user_roles = UserRole.objects.filter(user=user).select_related('role')
    if not user_roles.exists():
        return False, "У пользователя нет ролей"

    try:
        element = BusinessElement.objects.get(name=element_name)
    except BusinessElement.DoesNotExist:
        return False, f"Бизнес-элемент '{element_name}' не найден"

    for user_role in user_roles:
        try:
            rule = AccessRoleRule.objects.get(role=user_role.role, element=element)
            permission_field = f"{action}_permission"

            if not hasattr(rule, permission_field):
                continue

            has_permission = getattr(rule, permission_field)

            if action in ['read_all', 'update_all', 'delete_all']:
                if has_permission:
                    return True, None
            elif action in ['read', 'update', 'delete']:
                if has_permission:
                    if resource_owner_id is None or resource_owner_id == user.id:
                        return True, None
                    elif action == 'read' and rule.read_all_permission:
                        return True, None
                    elif action == 'update' and rule.update_all_permission:
                        return True, None
                    elif action == 'delete' and rule.delete_all_permission:
                        return True, None
            elif action == 'create':
                if has_permission:
                    return True, None

        except AccessRoleRule.DoesNotExist:
            continue

    return False, "Доступ запрещен"


def require_permission(element_name, action):
    """
    Декоратор для проверки прав доступа к view

    Usage:
        @require_permission('products', 'read')
        def my_view(request):
            ...
    """
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if not hasattr(request, 'user') or not request.user:
                return JsonResponse({'error': 'Требуется аутентификация'}, status=401)

            resource_owner_id = kwargs.get('owner_id') or getattr(request, 'resource_owner_id', None)

            has_permission, error_message = check_permission(
                request.user,
                element_name,
                action,
                resource_owner_id
            )

            if not has_permission:
                return JsonResponse({'error': error_message or 'Доступ запрещен'}, status=403)

            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
