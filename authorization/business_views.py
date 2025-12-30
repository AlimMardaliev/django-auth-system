"""
Mock-View для работы системы авторизации с бизнес-объектами
"""
from django.contrib.auth.models import AnonymousUser
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from users.models import User
from users.utils import get_user_from_request
from .permissions import check_permission


MOCK_PRODUCTS = [
    {'id': 1, 'name': 'Товар 1', 'price': 1000, 'owner_id': 1},
    {'id': 2, 'name': 'Товар 2', 'price': 2000, 'owner_id': 2},
    {'id': 3, 'name': 'Товар 3', 'price': 3000, 'owner_id': 1},
]

MOCK_ORDERS = [
    {'id': 1, 'total': 5000, 'status': 'pending', 'owner_id': 1},
    {'id': 2, 'total': 3000, 'status': 'completed', 'owner_id': 2},
    {'id': 3, 'total': 7000, 'status': 'pending', 'owner_id': 1},
]

MOCK_SHOPS = [
    {'id': 1, 'name': 'Магазин 1', 'address': 'Адрес 1', 'owner_id': 1},
    {'id': 2, 'name': 'Магазин 2', 'address': 'Адрес 2', 'owner_id': 2},
    {'id': 3, 'name': 'Магазин 3', 'address': 'Адрес 3', 'owner_id': 1},
]


@api_view(['GET', 'POST'])
def products_list(request):
    """Список товаров"""
    user = get_user_from_request(request)
    if not user:
        return Response({'error': 'Пользователь не авторизован'}, status=status.HTTP_401_UNAUTHORIZED)

    if request.method == 'GET':
        has_permission, error_message = check_permission(user, 'products', 'read')
        if not has_permission:
            return Response({'error': error_message}, status=status.HTTP_403_FORBIDDEN)

        has_read_all, _ = check_permission(user, 'products', 'read_all')

        if has_read_all:
            return Response({'products': MOCK_PRODUCTS}, status=status.HTTP_200_OK)
        else:
            user_products = [p for p in MOCK_PRODUCTS if p['owner_id'] == user.id]
            return Response({'products': user_products}, status=status.HTTP_200_OK)

    has_permission, error_message = check_permission(user, 'products', 'create')
    if not has_permission:
        return Response({'error': error_message}, status=status.HTTP_403_FORBIDDEN)

    new_product = {
        'id': len(MOCK_PRODUCTS) + 1,
        'name': request.data.get('name', 'Новый товар'),
        'price': request.data.get('price', 0),
        'owner_id': user.id
    }
    MOCK_PRODUCTS.append(new_product)
    return Response({'message': 'Товар создан', 'product': new_product}, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PUT', 'DELETE'])
def product_detail(request, product_id):
    """Детали товара"""
    user = get_user_from_request(request)
    if not user:
        return Response({'error': 'Пользователь не авторизован'}, status=status.HTTP_401_UNAUTHORIZED)

    product = next((p for p in MOCK_PRODUCTS if p['id'] == product_id), None)
    if not product:
        return Response({'error': 'Товар не найден'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        has_read_all, _ = check_permission(user, 'products', 'read_all')
        has_read, _ = check_permission(user, 'products', 'read', product['owner_id'])

        if has_read_all or (has_read and product['owner_id'] == user.id):
            return Response({'product': product}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Доступ запрещен'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'PUT':
        has_update_all, _ = check_permission(user, 'products', 'update_all')
        has_update, _ = check_permission(user, 'products', 'update', product['owner_id'])

        if has_update_all or (has_update and product['owner_id'] == user.id):
            product.update(request.data)
            return Response({'message': 'Товар обновлен', 'product': product}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Доступ запрещен'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'DELETE':
        has_delete_all, _ = check_permission(user, 'products', 'delete_all')
        has_delete, _ = check_permission(user, 'products', 'delete', product['owner_id'])

        if has_delete_all or (has_delete and product['owner_id'] == user.id):
            MOCK_PRODUCTS.remove(product)
            return Response({'message': 'Товар удален'}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Доступ запрещен'}, status=status.HTTP_403_FORBIDDEN)


@api_view(['GET', 'POST'])
def orders_list(request):
    """Список заказов"""
    user = get_user_from_request(request)
    if not user:
        return Response({'error': 'Пользователь не авторизован'}, status=status.HTTP_401_UNAUTHORIZED)

    if request.method == 'GET':
        has_permission, error_message = check_permission(user, 'orders', 'read')
        if not has_permission:
            return Response({'error': error_message}, status=status.HTTP_403_FORBIDDEN)

        has_read_all, _ = check_permission(user, 'orders', 'read_all')

        if has_read_all:
            return Response({'orders': MOCK_ORDERS}, status=status.HTTP_200_OK)
        else:
            user_orders = [o for o in MOCK_ORDERS if o['owner_id'] == user.id]
            return Response({'orders': user_orders}, status=status.HTTP_200_OK)

    has_permission, error_message = check_permission(user, 'orders', 'create')
    if not has_permission:
        return Response({'error': error_message}, status=status.HTTP_403_FORBIDDEN)

    new_order = {
        'id': len(MOCK_ORDERS) + 1,
        'total': request.data.get('total', 0),
        'status': 'pending',
        'owner_id': user.id
    }
    MOCK_ORDERS.append(new_order)
    return Response({'message': 'Заказ создан', 'order': new_order}, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PUT', 'DELETE'])
def order_detail(request, order_id):
    """Детали заказа"""
    user = get_user_from_request(request)
    if not user:
        return Response({'error': 'Пользователь не авторизован'}, status=status.HTTP_401_UNAUTHORIZED)

    order = next((o for o in MOCK_ORDERS if o['id'] == order_id), None)
    if not order:
        return Response({'error': 'Заказ не найден'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        has_read_all, _ = check_permission(user, 'orders', 'read_all')
        has_read, _ = check_permission(user, 'orders', 'read', order['owner_id'])

        if has_read_all or (has_read and order['owner_id'] == user.id):
            return Response({'order': order}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Доступ запрещен'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'PUT':
        has_update_all, _ = check_permission(user, 'orders', 'update_all')
        has_update, _ = check_permission(user, 'orders', 'update', order['owner_id'])

        if has_update_all or (has_update and order['owner_id'] == user.id):
            order.update(request.data)
            return Response({'message': 'Заказ обновлен', 'order': order}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Доступ запрещен'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'DELETE':
        has_delete_all, _ = check_permission(user, 'orders', 'delete_all')
        has_delete, _ = check_permission(user, 'orders', 'delete', order['owner_id'])

        if has_delete_all or (has_delete and order['owner_id'] == user.id):
            MOCK_ORDERS.remove(order)
            return Response({'message': 'Заказ удален'}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Доступ запрещен'}, status=status.HTTP_403_FORBIDDEN)


@api_view(['GET', 'POST'])
def shops_list(request):
    """Список магазинов"""
    user = get_user_from_request(request)
    if not user:
        return Response({'error': 'Пользователь не авторизован'}, status=status.HTTP_401_UNAUTHORIZED)

    if request.method == 'GET':
        has_permission, error_message = check_permission(user, 'shops', 'read')
        if not has_permission:
            return Response({'error': error_message}, status=status.HTTP_403_FORBIDDEN)

        has_read_all, _ = check_permission(user, 'shops', 'read_all')

        if has_read_all:
            return Response({'shops': MOCK_SHOPS}, status=status.HTTP_200_OK)
        else:
            user_shops = [s for s in MOCK_SHOPS if s['owner_id'] == user.id]
            return Response({'shops': user_shops}, status=status.HTTP_200_OK)

    has_permission, error_message = check_permission(user, 'shops', 'create')
    if not has_permission:
        return Response({'error': error_message}, status=status.HTTP_403_FORBIDDEN)

    new_shop = {
        'id': len(MOCK_SHOPS) + 1,
        'name': request.data.get('name', 'Новый магазин'),
        'address': request.data.get('address', ''),
        'owner_id': user.id
    }
    MOCK_SHOPS.append(new_shop)
    return Response({'message': 'Магазин создан', 'shop': new_shop}, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PUT', 'DELETE'])
def shop_detail(request, shop_id):
    """Детали магазина"""
    user = get_user_from_request(request)
    if not user:
        return Response({'error': 'Пользователь не авторизован'}, status=status.HTTP_401_UNAUTHORIZED)

    shop = next((s for s in MOCK_SHOPS if s['id'] == shop_id), None)
    if not shop:
        return Response({'error': 'Магазин не найден'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        has_read_all, _ = check_permission(user, 'shops', 'read_all')
        has_read, _ = check_permission(user, 'shops', 'read', shop['owner_id'])

        if has_read_all or (has_read and shop['owner_id'] == user.id):
            return Response({'shop': shop}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Доступ запрещен'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'PUT':
        has_update_all, _ = check_permission(user, 'shops', 'update_all')
        has_update, _ = check_permission(user, 'shops', 'update', shop['owner_id'])

        if has_update_all or (has_update and shop['owner_id'] == user.id):
            shop.update(request.data)
            return Response({'message': 'Магазин обновлен', 'shop': shop}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Доступ запрещен'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'DELETE':
        has_delete_all, _ = check_permission(user, 'shops', 'delete_all')
        has_delete, _ = check_permission(user, 'shops', 'delete', shop['owner_id'])

        if has_delete_all or (has_delete and shop['owner_id'] == user.id):
            MOCK_SHOPS.remove(shop)
            return Response({'message': 'Магазин удален'}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Доступ запрещен'}, status=status.HTTP_403_FORBIDDEN)
