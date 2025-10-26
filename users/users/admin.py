from django.contrib import admin

from users.models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    """Admin site for model User"""

    list_display = ('id', 'email', 'first_name', 'last_name', )
    list_display_links = ('id', 'email')

    fields = (
        ('email', 'phone', ),
        ('first_name', 'last_name',),
        ('date_joined', 'password_changed_at', ),
        'avatar',
        'is_active',
        'is_staff',
        'is_superuser',
    )

    def has_add_permission(self, request):
        return False
