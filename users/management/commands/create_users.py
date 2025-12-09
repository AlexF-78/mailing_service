from django.contrib.auth.models import User
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Создание тестовых пользователей с разными ролями"

    def handle(self, *args, **kwargs):
        # Создаем обычного пользователя
        user, created = User.objects.get_or_create(
            username="testuser", email="user@example.com", defaults={"is_active": True}
        )
        if created:
            user.set_password("testpass123")
            user.save()
            profile = user.profile
            profile.role = "user"
            profile.email_confirmed = True
            profile.save()
            self.stdout.write(
                self.style.SUCCESS(f"Создан пользователь: {user.username}")
            )

        # Создаем менеджера
        manager, created = User.objects.get_or_create(
            username="manager",
            email="manager@example.com",
            defaults={"is_active": True},
        )
        if created:
            manager.set_password("manager123")
            manager.save()
            profile = manager.profile
            profile.role = "manager"
            profile.email_confirmed = True
            profile.save()
            self.stdout.write(
                self.style.SUCCESS(f"Создан менеджер: {manager.username}")
            )

        # Создаем суперпользователя
        superuser, created = User.objects.get_or_create(
            username="admin",
            email="admin@example.com",
            defaults={"is_active": True, "is_staff": True, "is_superuser": True},
        )
        if created:
            superuser.set_password("admin123")
            superuser.save()
            profile = superuser.profile
            profile.role = "manager"  # Суперпользователь тоже менеджер
            profile.email_confirmed = True
            profile.save()
            self.stdout.write(
                self.style.SUCCESS(f"Создан суперпользователь: {superuser.username}")
            )

        self.stdout.write(self.style.SUCCESS("Все пользователи созданы успешно!"))
