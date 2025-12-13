from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from clients.models import Client
from mailings.models import Mailing


class Command(BaseCommand):
    help = "Назначение владельцев существующим клиентам и рассылкам"

    def handle(self, *args, **kwargs):
        # Получаем пользователя для назначения
        user = User.objects.get(username="testuser")

        # Назначаем владельца всем клиентам без владельца
        clients_updated = Client.objects.filter(owner__isnull=True).update(owner=user)
        self.stdout.write(
            self.style.SUCCESS(f"Назначены владельцы для {clients_updated} клиентов")
        )

        # Назначаем владельца всем рассылкам без владельца
        mailings_updated = Mailing.objects.filter(owner__isnull=True).update(owner=user)
        self.stdout.write(
            self.style.SUCCESS(f"Назначены владельцы для {mailings_updated} рассылок")
        )

        self.stdout.write(
            self.style.SUCCESS("Все существующие данные теперь имеют владельцев!")
        )
