from django.core.management.base import BaseCommand

from mailings.services import send_mailing_manual


class Command(BaseCommand):
    help = "Ручной запуск рассылки по требованию"

    def add_arguments(self, parser):
        parser.add_argument("mailing_id", type=int, help="ID рассылки для отправки")

    def handle(self, *args, **options):
        mailing_id = options["mailing_id"]

        self.stdout.write(f"Запуск ручной отправки рассылки ID={mailing_id}")

        result = send_mailing_manual(mailing_id)

        if result["success"]:
            self.stdout.write(self.style.SUCCESS(f"{result['message']}"))
            self.stdout.write(f"   Успешно: {result['success_count']}")
            self.stdout.write(f"   Ошибок: {result['error_count']}")
            self.stdout.write(f"   Всего: {result['total']}")
        else:
            self.stdout.write(self.style.ERROR(f"Ошибка: {result['error']}"))
