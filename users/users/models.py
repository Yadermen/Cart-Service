from django.contrib.auth.models import AbstractUser
from django.core.files.base import ContentFile
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.db import models

from users.managers import CustomUserManager
from users import validators
from users.utils import create_avatar
from config import constants


class CustomUser(AbstractUser):
    """User model"""

    username = None
    email = models.EmailField(
        unique=True,
        verbose_name=_('email'),
    )
    first_name = models.CharField(
        max_length=constants.CHARFIELD_MAX_LENGTH,
        null=True,
        blank=True,
        verbose_name=_('first name'),
    )
    last_name = models.CharField(
        max_length=constants.CHARFIELD_MAX_LENGTH,
        null=True,
        blank=True,
        verbose_name=_('last name'),
    )
    avatar = models.ImageField(
        upload_to='users/avatars',
        null=True,
        blank=True,
        verbose_name=_('avatar'),
    )
    phone = models.CharField(
        max_length=constants.CHARFIELD_MAX_LENGTH,
        null=True,
        blank=True,
        validators=(
            validators.validate_phone,
        ),
        verbose_name=_('phone number'),
    )
    password_changed_at = models.DateTimeField(
        default=timezone.now,
        verbose_name=_('password changed at'),
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')

    def __str__(self):
        return f'{self.email} ({self.first_name} {self.last_name})'

    def save(self, *args, **kwargs):
        self.full_clean()
        if not self.avatar:
            initial = ''
            if self.first_name:
                initial += self.first_name[0]
            if self.last_name:
                initial += self.last_name[0]
            if initial == '':
                initial += self.email[0:2]
            avatar = create_avatar(initial.upper())
            self.avatar = ContentFile(avatar.read(), f'{self.email}.png')

        super().save(*args, **kwargs)
