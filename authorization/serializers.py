from rest_framework import serializers
from .models import Role, BusinessElement, AccessRoleRule, UserRole
from users.serializers import UserProfileSerializer


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = '__all__'


class BusinessElementSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessElement
        fields = '__all__'


class AccessRoleRuleSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)
    element_name = serializers.CharField(source='element.name', read_only=True)

    class Meta:
        model = AccessRoleRule
        fields = '__all__'


class AccessRoleRuleCreateUpdateSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(write_only=True)
    element_name = serializers.CharField(write_only=True)

    class Meta:
        model = AccessRoleRule
        fields = (
            'role_name', 'element_name',
            'read_permission', 'read_all_permission',
            'create_permission',
            'update_permission', 'update_all_permission',
            'delete_permission', 'delete_all_permission'
        )

    def create(self, validated_data):
        role_name = validated_data.pop('role_name')
        element_name = validated_data.pop('element_name')

        try:
            role = Role.objects.get(name=role_name)
        except Role.DoesNotExist:
            raise serializers.ValidationError({'role_name': 'Роль не найдена'})

        try:
            element = BusinessElement.objects.get(name=element_name)
        except BusinessElement.DoesNotExist:
            raise serializers.ValidationError({'element_name': 'Бизнес-элемент не найден'})

        rule, created = AccessRoleRule.objects.get_or_create(
            role=role,
            element=element,
            defaults=validated_data
        )

        if not created:
            for key, value in validated_data.items():
                setattr(rule, key, value)
            rule.save()

        return rule

    def update(self, instance, validated_data):
        role_name = validated_data.pop('role_name', None)
        element_name = validated_data.pop('element_name', None)

        if role_name:
            try:
                instance.role = Role.objects.get(name=role_name)
            except Role.DoesNotExist:
                raise serializers.ValidationError({'role_name': 'Роль не найдена'})

        if element_name:
            try:
                instance.element = BusinessElement.objects.get(name=element_name)
            except BusinessElement.DoesNotExist:
                raise serializers.ValidationError({'element_name': 'Бизнес-элемент не найден'})

        for key, value in validated_data.items():
            setattr(instance, key, value)

        instance.save()
        return instance


class UserRoleSerializer(serializers.ModelSerializer):
    user = UserProfileSerializer(read_only=True)
    role = RoleSerializer(read_only=True)
    user_email = serializers.EmailField(write_only=True)
    role_name = serializers.CharField(write_only=True)

    class Meta:
        model = UserRole
        fields = '__all__'

    def create(self, validated_data):
        from users.models import User
        user_email = validated_data.pop('user_email')
        role_name = validated_data.pop('role_name')

        try:
            user = User.objects.get(email=user_email)
        except User.DoesNotExist:
            raise serializers.ValidationError({'user_email': 'Пользователь не найден'})

        try:
            role = Role.objects.get(name=role_name)
        except Role.DoesNotExist:
            raise serializers.ValidationError({'role_name': 'Роль не найдена'})

        user_role, created = UserRole.objects.get_or_create(
            user=user,
            role=role,
            defaults=validated_data
        )

        return user_role

