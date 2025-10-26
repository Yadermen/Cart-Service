from django.core.management import BaseCommand

from users.models import CustomUser


class Command(BaseCommand):
    """Create superuser"""

    def handle(self, *args, **options):
        try:
            CustomUser.objects.create_superuser(
                email='admin@email.com',
                password='admin',
            )
            self.stdout.write(self.style.SUCCESS('Superuser created successfully.'))
        except Exception as e:
            self.stdout.write(self.style.WARNING('Superuser has not been created.'))
            self.stdout.write(self.style.WARNING(f'Error: {e}'))

