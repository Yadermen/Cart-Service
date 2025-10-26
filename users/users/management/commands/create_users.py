import random

from django.core.management import BaseCommand
from faker import Faker

from users.models import CustomUser


class Command(BaseCommand):
    """Create test users"""

    def handle(self, *args, **options):
        fake = Faker()
        count = 0
        area_codes = ['212', '213', '305', '415', '617', '202', '312', '702',
                      '503', '404']

        for _ in range(10):
            if random.randint(0, 1):
                first_name = fake.first_name_male()
                last_name = fake.last_name_male()
            else:
                first_name = fake.first_name_female()
                last_name = fake.last_name_female()
            email = f'{last_name}_{first_name[0]}@email.com'.lower()
            phone = f'+1{random.choice(area_codes)}{random.randint(2,9)}{random.randint(100000, 999999)}'
            password = '123'

            try:
                CustomUser.objects.create_user(
                    email=email,
                    first_name=first_name,
                    last_name=last_name,
                    phone=phone,
                    password=password,
                )
                count +=1
            except Exception as e:
                print(phone)
                print(e)

        if count == 0:
            self.stdout.write(
                self.style.ERROR('No user has been created.'))
        else:
            self.stdout.write(
                self.style.SUCCESS(f'{count} user`s created successfully.'))
