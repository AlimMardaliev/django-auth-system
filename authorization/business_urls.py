from django.urls import path
from . import business_views

urlpatterns = [
    path('products/', business_views.products_list, name='products_list'),
    path('products/<int:product_id>/', business_views.product_detail, name='product_detail'),
    path('orders/', business_views.orders_list, name='orders_list'),
    path('orders/<int:order_id>/', business_views.order_detail, name='order_detail'),
    path('shops/', business_views.shops_list, name='shops_list'),
    path('shops/<int:shop_id>/', business_views.shop_detail, name='shop_detail'),
]

