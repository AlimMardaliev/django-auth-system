# Система аутентификации и авторизации

Backend-приложение с собственной системой аутентификации и авторизации на Django REST Framework и PostgreSQL.

## Описание

Реализована кастомная система аутентификации и авторизации без использования стандартных решений Django "из коробки". Система включает:

- Кастомную модель пользователя с хешированием паролей через bcrypt
- JWT токены для аутентификации
- Систему разграничения прав доступа на основе ролей (RBAC)
- API для управления правилами доступа
- Mock бизнес-объекты для работы системы

## Технологии

- Django 4.2.7
- Django REST Framework 3.14.0
- PostgreSQL
- bcrypt 4.1.2
- PyJWT 2.8.0
- python-dotenv 1.0.0

## Установка и запуск

### 1. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 2. Настройка PostgreSQL

Установите PostgreSQL и создайте базу данных:

```sql
CREATE DATABASE auth_system_db;
```

### 3. Настройка переменных окружения

Создайте файл `.env` в корне проекта (можно скопировать из `env.example`):

```env
USE_SQLITE=False
DB_NAME=auth_system_db
DB_USER=postgres
DB_PASSWORD=ваш_пароль_postgres
DB_HOST=localhost
DB_PORT=5432
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret-key
```

### 4. Применение миграций

```bash
python manage.py migrate
```

### 5. Создание тестовых данных

```bash
python manage.py init_test_data
```

Это создаст:
- Роли: admin, manager, user
- Бизнес-элементы: products, orders, shops, users
- Правила доступа для каждой роли
- Тестовых пользователей:
  - `admin@example.com` / `admin123` (администратор)
  - `manager@example.com` / `manager123` (менеджер)
  - `user@example.com` / `user123` (пользователь)

### 6. Запуск сервера

```bash
python manage.py runserver
```

## Структура базы данных и система доступа

### Описание схемы управления ограничениями доступа

Система разграничения прав доступа основана на модели **Role-Based Access Control (RBAC)** с расширенными возможностями управления правами на уровне отдельных бизнес-элементов.

#### Основные принципы:

1. **Пользователи** (`users`) - основные сущности системы
2. **Роли** (`roles`) - определяют типы пользователей (admin, manager, user)
3. **Бизнес-элементы** (`business_elements`) - объекты приложения, к которым применяется контроль доступа (products, orders, shops, users)
4. **Правила доступа** (`access_roles_rules`) - определяют, какие действия может выполнять роль с конкретным бизнес-элементом
5. **Связь пользователь-роль** (`user_roles`) - назначает роли пользователям

#### Логика работы:

1. Пользователь входит в систему и получает JWT токен
2. При каждом запросе middleware идентифицирует пользователя по токену
3. Система получает все роли пользователя из таблицы `user_roles`
4. Для каждой роли проверяются правила доступа из таблицы `access_roles_rules`
5. Если найдено правило с нужным правом - доступ разрешен, иначе - 403 Forbidden

#### Типы прав доступа:

- **read_permission** - чтение своих объектов (проверяется owner_id)
- **read_all_permission** - чтение всех объектов
- **create_permission** - создание новых объектов
- **update_permission** - обновление своих объектов
- **update_all_permission** - обновление всех объектов
- **delete_permission** - удаление своих объектов
- **delete_all_permission** - удаление всех объектов

### Таблицы базы данных

#### Таблица `users`
Хранит информацию о пользователях системы.

**Поля:**
- `id` - уникальный идентификатор
- `email` - email пользователя (уникальный, используется для входа)
- `first_name` - имя
- `last_name` - фамилия
- `middle_name` - отчество
- `password_hash` - хеш пароля (bcrypt)
- `is_active` - активен ли аккаунт (для мягкого удаления)
- `is_staff`, `is_superuser` - флаги для админки Django
- `created_at`, `updated_at` - даты создания и обновления

#### Таблица `sessions`
Хранит активные сессии пользователей с JWT токенами.

**Поля:**
- `id` - уникальный идентификатор
- `user_id` - ссылка на пользователя
- `token` - JWT токен
- `expires_at` - время истечения сессии
- `is_active` - активна ли сессия
- `created_at` - дата создания

#### Таблица `roles`
Роли пользователей в системе.

**Поля:**
- `id` - уникальный идентификатор
- `name` - название роли (уникальное)
- `description` - описание роли

#### Таблица `business_elements`
Объекты бизнес-приложения, к которым применяется контроль доступа.

**Поля:**
- `id` - уникальный идентификатор
- `name` - название элемента (уникальное)
- `description` - описание элемента

#### Таблица `access_roles_rules`
Правила доступа ролей к бизнес-элементам.

**Поля:**
- `id` - уникальный идентификатор
- `role_id` - ссылка на роль
- `element_id` - ссылка на бизнес-элемент
- `read_permission` - право на чтение своих объектов
- `read_all_permission` - право на чтение всех объектов
- `create_permission` - право на создание
- `update_permission` - право на обновление своих объектов
- `update_all_permission` - право на обновление всех объектов
- `delete_permission` - право на удаление своих объектов
- `delete_all_permission` - право на удаление всех объектов

#### Таблица `user_roles`
Связь пользователей с ролями (многие-ко-многим).

**Поля:**
- `id` - уникальный идентификатор
- `user_id` - ссылка на пользователя
- `role_id` - ссылка на роль

## API Endpoints

### Аутентификация

- `POST /api/auth/register/` - Регистрация нового пользователя
- `POST /api/auth/login/` - Вход в систему (возвращает JWT токен)
- `POST /api/auth/logout/` - Выход из системы
- `GET /api/auth/profile/` - Получение профиля текущего пользователя
- `PUT /api/auth/profile/` - Обновление профиля
- `DELETE /api/auth/profile/` - Мягкое удаление аккаунта (is_active=False)

### Бизнес-объекты (Mock)

- `GET /api/business/products/` - Список товаров
- `POST /api/business/products/` - Создание товара
- `GET /api/business/products/<id>/` - Детали товара
- `PUT /api/business/products/<id>/` - Обновление товара
- `DELETE /api/business/products/<id>/` - Удаление товара

- `GET /api/business/orders/` - Список заказов
- `POST /api/business/orders/` - Создание заказа
- `GET /api/business/orders/<id>/` - Детали заказа
- `PUT /api/business/orders/<id>/` - Обновление заказа
- `DELETE /api/business/orders/<id>/` - Удаление заказа

- `GET /api/business/shops/` - Список магазинов
- `POST /api/business/shops/` - Создание магазина
- `GET /api/business/shops/<id>/` - Детали магазина
- `PUT /api/business/shops/<id>/` - Обновление магазина
- `DELETE /api/business/shops/<id>/` - Удаление магазина

### Управление правилами доступа (только для администратора)

- `GET /api/authorization/roles/` - Список ролей
- `POST /api/authorization/roles/` - Создание роли
- `GET /api/authorization/roles/<id>/` - Детали роли
- `PUT /api/authorization/roles/<id>/` - Обновление роли
- `DELETE /api/authorization/roles/<id>/` - Удаление роли

- `GET /api/authorization/business-elements/` - Список бизнес-элементов
- `POST /api/authorization/business-elements/` - Создание элемента
- `GET /api/authorization/business-elements/<id>/` - Детали элемента
- `PUT /api/authorization/business-elements/<id>/` - Обновление элемента
- `DELETE /api/authorization/business-elements/<id>/` - Удаление элемента

- `GET /api/authorization/access-rules/` - Список правил доступа
- `POST /api/authorization/access-rules/` - Создание правила
- `GET /api/authorization/access-rules/<id>/` - Детали правила
- `PUT /api/authorization/access-rules/<id>/` - Обновление правила
- `DELETE /api/authorization/access-rules/<id>/` - Удаление правила

- `GET /api/authorization/user-roles/` - Список связей пользователь-роль
- `POST /api/authorization/user-roles/` - Назначение роли пользователю
- `DELETE /api/authorization/user-roles/<id>/` - Удаление связи

## Использование API

### Аутентификация

Все защищенные endpoints требуют заголовок:
```
Authorization: Bearer <JWT_TOKEN>
```

### Примеры запросов

**Регистрация:**
```bash
POST /api/auth/register/
{
  "email": "user@example.com",
  "first_name": "Иван",
  "last_name": "Иванов",
  "password": "password123",
  "password_confirm": "password123"
}
```

**Вход:**
```bash
POST /api/auth/login/
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Получение профиля:**
```bash
GET /api/auth/profile/
Headers: Authorization: Bearer <token>
```

## Обработка ошибок

- **401 Unauthorized** - возвращается, когда пользователь не авторизован (нет токена или токен невалидный)
- **403 Forbidden** - возвращается, когда пользователь авторизован, но не имеет прав доступа к ресурсу

## Особенности реализации

- Кастомная модель пользователя (не использует стандартную Django User)
- Кастомное хеширование паролей через bcrypt (не Django стандарт)
- Кастомная генерация JWT токенов через PyJWT (не djangorestframework-simplejwt)
- Кастомный middleware для аутентификации
- Кастомная система проверки прав доступа
- Сессии хранятся в базе данных
