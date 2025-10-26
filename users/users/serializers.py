import random
import secrets

from django.contrib.auth import authenticate
from django.core.cache import cache
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers, exceptions, validators
from rest_framework_simplejwt.tokens import RefreshToken

from users.utils import send_confirmation_code
from users.models import CustomUser
from users import validators as user_validators
from config import constants, settings


class UserBaseSerializer(serializers.ModelSerializer):
    """Base User Serializer (for inheritance)"""

    class Meta:
        model = CustomUser
        fields = (
            'email',
            'first_name',
            'last_name',
            'avatar',
            'phone',
            'password_changed_at',
        )
        read_only_fields = (
            'password_changed_at',
        )


class UserCreateSerializer(UserBaseSerializer):
    """Serializer for create User"""

    code = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ('email', 'first_name', 'last_name', 'code', 'password')

    def validate(self, attrs):
        email = attrs.get('email')
        code_in_request = attrs.get('code')
        code_in_cache = cache.get(f'conf_code_{email}')

        if str(code_in_request) != str(code_in_cache):
            raise serializers.ValidationError({'code': ['Invalid pair: email and code.']})

        return attrs

    def create(self, validated_data):
        validated_data.pop('code', None)
        user = CustomUser.objects.create_user(**validated_data)
        return user


class UserRetrieveUpdateSerializer(UserBaseSerializer):
    """Serializer for retrieve or update User"""

    phone = serializers.CharField(
        validators=(user_validators.validate_phone, ),
    )

    class Meta(UserBaseSerializer.Meta):
        read_only_fields = UserBaseSerializer.Meta.read_only_fields + (
            'email',
        )


class CreateConfirmationCodeSerializer(serializers.Serializer):
    """Serializer for create mail confirmation code"""
    TARGET_CHOICES = [
        ('registration', 'registration'),
        ('password_recovery', 'password_recovery'),
    ]

    email = serializers.EmailField(
        max_length=constants.CHARFIELD_MAX_LENGTH,
    )
    target = serializers.ChoiceField(choices=TARGET_CHOICES)
    code = serializers.IntegerField(read_only=True)

    def validate(self, attrs):
        target = attrs.get('target')
        user = CustomUser.objects.filter(email=attrs.get('email')).first()
        if target == 'password_recovery':
            if not user:
                raise exceptions.ValidationError(
                    {'email': _('No user found with this email.')},
                    code=400
                )
        elif target == 'registration':
            if user:
                raise exceptions.ValidationError(
                    {'email': _('User with this email has already been registered.')},
                    code=400
                )
        return super().validate(attrs)

    def create(self, validated_data):
        code = secrets.randbelow(9000) + 1000
        email = validated_data.get('email')
        cache.set(code, email, timeout=constants.CONFIRMATION_CODE_TIMEOUT)

        if settings.EMAIL_HOST_USER != '':
            send_confirmation_code(
                email_to=email,
                target=validated_data.get('target'),
                code=code,
            )

        validated_data['code'] = code

        return validated_data


class UserPasswordUpdateSerializer(serializers.ModelSerializer):
    """Serializer for update User password"""

    old_password = serializers.CharField(write_only=True, )
    new_password = serializers.CharField(write_only=True, )

    class Meta:
        model = CustomUser
        fields = (
            'old_password',
            'new_password',
        )

    def update(self, instance, validated_data):
        old_password = validated_data.get('old_password')
        if not instance.check_password(old_password):
            raise serializers.ValidationError(
                {'old_password': _('Wrong old password.')}
            )
        new_password = validated_data.get('new_password')
        instance.set_password(new_password)
        instance.password_changed_at = timezone.now().date()
        instance.save()

        return instance


class UserPasswordRecoverySerializer(serializers.Serializer):
    """Serializer for recovery User password"""

    new_password = serializers.CharField(write_only=True, )
    code = serializers.IntegerField(write_only=True, )

    class Meta:
        fields = (
            'new_password',
            'code',
        )

    def validate(self, attrs):
        code = attrs.get('code')
        email = cache.get(code)
        user = CustomUser.objects.filter(email=email).first()
        if not user:
            raise exceptions.ValidationError(
                {'code': _('Invalid code.')}, code=400
            )
        self.instance = user
        return super().validate(attrs)

    def update(self, instance, validated_data):
        new_password = validated_data.pop('new_password', None)
        code = validated_data.get('code')

        if new_password:
            instance.set_password(new_password)
            instance.password_changed_at = timezone.now().date()
            instance.save()

        if code:
            cache.delete(code)

        return instance


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True, )
    password = serializers.CharField(
        style={'input_type': 'password'}, required=True,
    )
    access = serializers.CharField(max_length=255, read_only=True, )
    refresh = serializers.CharField(max_length=255, read_only=True, )

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        user = authenticate(
            request=self.context.get('request'),
            email=email,
            password=password,
        )

        if not user:
            raise exceptions.AuthenticationFailed(
                {'email_or_password':
                     _('Unable to log in with provided credentials.')}
            )

        if not user.is_active:
            raise exceptions.ValidationError(
                {'user_deactivated': _('This user has been deactivated.')}
            )

        refresh = RefreshToken.for_user(user)

        return {
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }
