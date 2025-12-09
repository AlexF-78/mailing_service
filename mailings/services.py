from django.core.mail import send_mail
from django.utils import timezone

from .models import Mailing, MailingAttempt


def send_mailing_manual(mailing_id):
    """
    Ручной запуск рассылки по требованию.
    Возвращает словарь с результатами.
    """
    try:
        mailing = Mailing.objects.get(id=mailing_id)
    except Mailing.DoesNotExist:
        return {"success": False, "error": "Рассылка не найдена"}

    # 1. Проверка времени
    now = timezone.now()
    if not (mailing.start_time <= now <= mailing.end_time):
        return {
            "success": False,
            "error": "Время отправки не соответствует расписанию.",
        }

    # 2. Определение получателей
    clients = mailing.clients.all()
    if not clients:
        return {"success": False, "error": "Нет получателей для рассылки"}

    # 3. Отправка писем
    success_count = 0
    error_count = 0

    for client in clients:
        try:
            # Отправка письма через send_mail()
            send_mail(
                subject=mailing.message_template.subject,
                message=mailing.message_template.body,
                from_email=None,  # Используется DEFAULT_FROM_EMAIL
                recipient_list=[client.email],
                fail_silently=False,
            )

            # Создаем запись о попытке со статусом 'Успешно'
            MailingAttempt.objects.create(
                mailing=mailing,
                status="success",
                server_response="Письмо успешно отправлено",
            )
            success_count += 1

        except Exception as e:
            # Создаем запись о попытке со статусом 'Не успешно'
            MailingAttempt.objects.create(
                mailing=mailing, status="failed", server_response=str(e)
            )
            error_count += 1

    return {
        "success": True,
        "message": f"Отправлено {success_count} из {len(clients)} писем",
        "success_count": success_count,
        "error_count": error_count,
        "total": len(clients),
    }
