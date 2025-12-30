"""
Команда для создания тестовых данных в системе
"""
from django.core.management.base import BaseCommand
from authorization.models import Role, BusinessElement, AccessRoleRule, UserRole
from users.models import User


class Command(BaseCommand):
    help = 'Создает тестовые данные для системы авторизации'

    def handle(self, *args, **options):
        self.stdout.write('Создание тестовых данных...')

        # Создаем роли
        admin_role, _ = Role.objects.get_or_create(
            name='admin',
            defaults={'description': 'Администратор системы'}
        )
        manager_role, _ = Role.objects.get_or_create(
            name='manager',
            defaults={'description': 'Менеджер'}
        )
        user_role, _ = Role.objects.get_or_create(
            name='user',
            defaults={'description': 'Обычный пользователь'}
        )

        self.stdout.write(self.style.SUCCESS(f'Созданы роли: {admin_role.name}, {manager_role.name}, {user_role.name}'))

        # Создаем бизнес-элементы
        products_element, _ = BusinessElement.objects.get_or_create(
            name='products',
            defaults={'description': 'Товары'}
        )
        orders_element, _ = BusinessElement.objects.get_or_create(
            name='orders',
            defaults={'description': 'Заказы'}
        )
        shops_element, _ = BusinessElement.objects.get_or_create(
            name='shops',
            defaults={'description': 'Магазины'}
        )
        users_element, _ = BusinessElement.objects.get_or_create(
            name='users',
            defaults={'description': 'Пользователи'}
        )

        self.stdout.write(self.style.SUCCESS(f'Созданы бизнес-элементы: products, orders, shops, users'))

        # Создаем правила доступа для администратора (все права на все элементы)
        admin_elements = [products_element, orders_element, shops_element, users_element]
        for element in admin_elements:
            AccessRoleRule.objects.get_or_create(
                role=admin_role,
                element=element,
                defaults={
                    'read_permission': True,
                    'read_all_permission': True,
                    'create_permission': True,
                    'update_permission': True,
                    'update_all_permission': True,
                    'delete_permission': True,
                    'delete_all_permission': True,
                }
            )

        self.stdout.write(self.style.SUCCESS('Созданы правила доступа для администратора'))

        # Создаем правила доступа для менеджера
        # Менеджер может читать и обновлять все товары, заказы и магазины, но не удалять
        manager_elements = [products_element, orders_element, shops_element]
        for element in manager_elements:
            AccessRoleRule.objects.get_or_create(
                role=manager_role,
                element=element,
                defaults={
                    'read_permission': True,
                    'read_all_permission': True,
                    'create_permission': True,
                    'update_permission': True,
                    'update_all_permission': True,
                    'delete_permission': False,
                    'delete_all_permission': False,
                }
            )

        self.stdout.write(self.style.SUCCESS('Созданы правила доступа для менеджера'))

        # Создаем правила доступа для обычного пользователя
        # Пользователь может только читать и создавать свои товары, заказы и магазины
        user_elements = [products_element, orders_element, shops_element]
        for element in user_elements:
            AccessRoleRule.objects.get_or_create(
                role=user_role,
                element=element,
                defaults={
                    'read_permission': True,
                    'read_all_permission': False,
                    'create_permission': True,
                    'update_permission': True,
                    'update_all_permission': False,
                    'delete_permission': True,
                    'delete_all_permission': False,
                }
            )

        self.stdout.write(self.style.SUCCESS('Созданы правила доступа для пользователя'))

        # Создаем тестового администратора, если его нет
        admin_user, created = User.objects.get_or_create(
            email='admin@example.com',
            defaults={
                'first_name': 'Admin',
                'last_name': 'User',
                'is_active': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Создан администратор: admin@example.com / admin123'))

        # Назначаем роль администратора
        UserRole.objects.get_or_create(user=admin_user, role=admin_role)
        self.stdout.write(self.style.SUCCESS('Роль администратора назначена'))

        # Создаем тестового менеджера
        manager_user, created = User.objects.get_or_create(
            email='manager@example.com',
            defaults={
                'first_name': 'Manager',
                'last_name': 'User',
                'is_active': True,
            }
        )
        if created:
            manager_user.set_password('manager123')
            manager_user.save()
            self.stdout.write(self.style.SUCCESS('Создан менеджер: manager@example.com / manager123'))

        UserRole.objects.get_or_create(user=manager_user, role=manager_role)
        self.stdout.write(self.style.SUCCESS('Роль менеджера назначена'))

        # Создаем тестового пользователя
        test_user, created = User.objects.get_or_create(
            email='user@example.com',
            defaults={
                'first_name': 'Test',
                'last_name': 'User',
                'is_active': True,
            }
        )
        if created:
            test_user.set_password('user123')
            test_user.save()
            self.stdout.write(self.style.SUCCESS('Создан пользователь: user@example.com / user123'))

        UserRole.objects.get_or_create(user=test_user, role=user_role)
        self.stdout.write(self.style.SUCCESS('Роль пользователя назначена'))

        self.stdout.write(self.style.SUCCESS('\nТестовые данные успешно созданы!'))
        self.stdout.write(self.style.SUCCESS('\nТестовые учетные записи:'))
        self.stdout.write(self.style.SUCCESS('  Администратор: admin@example.com / admin123'))
        self.stdout.write(self.style.SUCCESS('  Менеджер: manager@example.com / manager123'))
        self.stdout.write(self.style.SUCCESS('  Пользователь: user@example.com / user123'))

