from django.db import models
from users.models import User


class Role(models.Model):
    """Роли пользователей в системе"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'roles'

    def __str__(self):
        return self.name


class UserRole(models.Model):
    """Связь пользователей с ролями"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='user_roles')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'user_roles'
        unique_together = ('user', 'role')

    def __str__(self):
        return f"{self.user.email} - {self.role.name}"


class BusinessElement(models.Model):
    """Объекты бизнес-приложения, к которым применяется система доступа"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'business_elements'

    def __str__(self):
        return self.name


class AccessRoleRule(models.Model):
    """Правила доступа ролей к бизнес-элементам"""
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='access_rules')
    element = models.ForeignKey(BusinessElement, on_delete=models.CASCADE, related_name='access_rules')

    # Права доступа
    read_permission = models.BooleanField(default=False)  # Чтение своих объектов
    read_all_permission = models.BooleanField(default=False)  # Чтение всех объектов
    create_permission = models.BooleanField(default=False)  # Создание объектов
    update_permission = models.BooleanField(default=False)  # Обновление своих объектов
    update_all_permission = models.BooleanField(default=False)  # Обновление всех объектов
    delete_permission = models.BooleanField(default=False)  # Удаление своих объектов
    delete_all_permission = models.BooleanField(default=False)  # Удаление всех объектов

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'access_roles_rules'
        unique_together = ('role', 'element')

    def __str__(self):
        return f"{self.role.name} -> {self.element.name}"

