from django.urls import path
from . import views

urlpatterns = [
    path('roles/', views.roles_list, name='roles_list'),
    path('roles/<int:role_id>/', views.role_detail, name='role_detail'),
    path('business-elements/', views.business_elements_list, name='business_elements_list'),
    path('business-elements/<int:element_id>/', views.business_element_detail, name='business_element_detail'),
    path('access-rules/', views.access_rules_list, name='access_rules_list'),
    path('access-rules/<int:rule_id>/', views.access_rule_detail, name='access_rule_detail'),
    path('user-roles/', views.user_roles_list, name='user_roles_list'),
    path('user-roles/<int:user_role_id>/', views.user_role_delete, name='user_role_delete'),
]

