from config import constants
from django.core.cache import cache
from django.utils.crypto import get_random_string
from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import generics, status, permissions, serializers
from rest_framework.generics import RetrieveUpdateAPIView, UpdateAPIView
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from users.models import CustomUser
from users import serializers as user_serializers



@extend_schema(
    tags=[_('Users')],
    summary=_('User registration'),
)
class UserCreateAPIView(generics.CreateAPIView):
    """User registration.\n
    First, create a confirmation code in the endpoint
    `POST /backend/users/confirmation-code/`
    with param `"target": "registration"`.
    Paste the received code into the field `code`.
    The code is valid for 5 minutes."""

    queryset = CustomUser.objects.all()
    serializer_class = user_serializers.UserCreateSerializer


@extend_schema(
    tags=[_('Users')],
    summary=_('Create confirmation code'),
)
class ConfirmationCodeCreateAPIView(generics.CreateAPIView):
    """Create a confirmation code.\n
    The code is valid for 5 minutes.
    For development, the code is returned in the response body.
    In the product, the code will be excluded from the response body
    and will only be sent to the email.\n
    Use `"target": "registration"` to register a new user
    and `"target": "password_recovery"` to recover user password."""

    serializer_class = user_serializers.CreateConfirmationCodeSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email']
        target = serializer.validated_data['target']
        code = get_random_string(4, allowed_chars='0123456789')

        cache.set(f'conf_code_{email}', code, constants.CONFIRMATION_CODE_TIMEOUT)
        return Response({'email': email, 'target': target, 'code': code}, status=status.HTTP_201_CREATED)


@extend_schema(
    tags=[_('Users')],
    request=user_serializers.UserRetrieveUpdateSerializer,
    responses={
        200: user_serializers.UserRetrieveUpdateSerializer,
    },
)

class UserMeView(RetrieveUpdateAPIView):
    """Retrieve and update current user"""
    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(
        summary=_('Get user info'),
        description=_('Return information about the current user.<br>'
                      'Available only to authorized users.')
    )
    def get(self, request):
        serializer = user_serializers.UserRetrieveUpdateSerializer(
            request.user)
        return Response(serializer.data)

    @extend_schema(
        summary=_('Update user info'),
        description=_('Update the information of the current user '
                      '(except for the password).<br> '
                      'Available only to authorized users.<br>'
                      'To change the password, '
                      'use the endpoint `POST /backend/users/me/password/`')
    )
    def patch(self, request):
        serializer = user_serializers.UserRetrieveUpdateSerializer(
            request.user,
            data=request.data,
            partial=True,
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    tags=[_('Users')],
    summary=_('Update user password'),
    request=user_serializers.UserPasswordUpdateSerializer,
    responses={
        200: inline_serializer(
            name='successful_responses',
            fields={"status": serializers.CharField()},
        ),
    }
)
class PasswordMeUpdateAPIView(UpdateAPIView):
    """Update user password.\n
    Available only to authorized users.\n
    Need to send the old and new password."""

    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        serializer = user_serializers.UserPasswordUpdateSerializer(
            request.user,
            data=request.data,
        )
        if serializer.is_valid():
            serializer.save()
            return Response({'status': 'successful'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    tags=[_('Users')],
    summary=_('Recovery user password'),
    request=user_serializers.UserPasswordRecoverySerializer,
    responses={
        200: inline_serializer(
            name='successful_responses',
            fields={"status": serializers.CharField()},
        ),
    }
)
class PasswordRecoveryAPIView(APIView):
    """Recovery user password.\n
    First, create a confirmation code in the endpoint
    `POST /backend/users/confirmation-code/`
    with param `"target": "password_recovery"`
    Paste the received code into the field `code`.
    The code is valid for 5 minutes.\n
    Need to send the code and new password."""

    def post(self, request):
        serializer = user_serializers.UserPasswordRecoverySerializer(
            data=request.data,
        )
        if serializer.is_valid():
            serializer.save()
            return Response({'status': 'successful'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    tags=[_('Users')],
    summary=_('User authorization'),
)
class LoginView(TokenObtainPairView):
    serializer_class = user_serializers.LoginSerializer


@extend_schema(
    tags=[_('Users')],
    summary=_('Update access token'),
)
class TokenRefreshView(TokenRefreshView):
    pass
