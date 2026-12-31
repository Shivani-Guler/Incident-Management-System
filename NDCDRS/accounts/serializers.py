from django.conf import settings
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import User


class UserSerializer(serializers.ModelSerializer):
    """Read shape — matches what the frontend's allUsers rows expect."""
    name = serializers.CharField(source='get_full_name', read_only=True)
    avatar = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'name', 'email', 'role', 'phone', 'color', 'avatar',
            'department', 'employee_id', 'is_active',
        ]


class UserCreateSerializer(serializers.ModelSerializer):
    """Write shape — used for both create (POST) and edit (PATCH/PUT).

    Password is required when creating a new user, but optional when
    editing an existing one (leave the password field blank in the
    frontend form to keep the current password)."""
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)
    first_name = serializers.CharField(required=False, allow_blank=True)
    last_name = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = User
        fields = [
            'id', 'email', 'password', 'first_name', 'last_name', 'role',
            'phone', 'color', 'department', 'employee_id', 'is_active',
        ]

    def validate_email(self, value):
        value = value.strip().lower()
        domain = settings.ALLOWED_EMAIL_DOMAIN
        changed = self.instance is None or value != self.instance.email.lower()
        if domain and changed and not value.endswith('@' + domain):
            raise serializers.ValidationError(f'Email must be an official @{domain} address.')
        return value

    def validate(self, attrs):
        # self.instance is None on create, set on update — this is how DRF
        # ModelSerializer tells the two apart within one serializer class.
        if self.instance is None and not attrs.get('password'):
            raise serializers.ValidationError({'password': 'Password is required to create a new employee.'})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop('password')
        validated_data.setdefault('username', validated_data['email'])
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class NDCDRSTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['role'] = user.role
        token['name'] = user.get_full_name()
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = UserSerializer(self.user).data
        return data
