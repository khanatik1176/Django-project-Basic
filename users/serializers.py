from rest_framework import serializers

from roles.models import Role
from .models import User
from django.contrib.auth.hashers import make_password
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken

class UserSerializer(serializers.ModelSerializer):
    role = serializers.SlugRelatedField(read_only=True, slug_field='name')

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'is_banned']
        extra_kwargs = {'password': {'write_only': True}}

class RegisterSerializer(serializers.ModelSerializer):

    role = serializers.SlugRelatedField(read_only=True, slug_field='name')

    class Meta:
        model = User
        fields = ['username', 'email','password', 'role']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):

        password = validated_data.pop('password', None)

        if password:
            validated_data['password'] = make_password(password)
        
        if not validated_data.get('role'):
            role_obj, _ = Role.objects.get_or_create(name='User')
            validated_data['role'] = role_obj

        return User.objects.create(**validated_data)

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            raise serializers.ValidationError('Invalid email or password')

        if not user.check_password(password):
            raise serializers.ValidationError('Invalid email or password')

        if getattr(user, "is_banned", False):
            raise serializers.ValidationError('This account is banned.')

        refresh = RefreshToken.for_user(user)
        return {
            'refresh_token': str(refresh),
            'access_token': str(refresh.access_token),
            'user': UserSerializer(user).data
        }
