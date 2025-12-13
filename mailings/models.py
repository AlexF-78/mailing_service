from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone

from clients.models import Client


class MessageTemplate(models.Model):
    """Модель шаблона сообщения"""

    subject = models.CharField(
        verbose_name="Тема письма", max_length=200, help_text="Введите тему письма"
    )

    body = models.TextField(
        verbose_name="Тело письма", help_text="Введите текст письма"
    )

    created_at = models.DateTimeField(verbose_name="Дата создания", auto_now_add=True)

    updated_at = models.DateTimeField(verbose_name="Дата обновления", auto_now=True)

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="message_templates",
        verbose_name="Владелец",
        null=True,
        blank=True
    )

    class Meta:
        verbose_name = "Шаблон сообщения"
        verbose_name_plural = "Шаблоны сообщений"
        ordering = ["-created_at"]

    def __str__(self):
        return self.subject


class Mailing(models.Model):
    """Модель рассылки сообщений."""

    # Статусы рассылки
    STATUS_CHOICES = [
        ("Создана", "Создана"),
        ("Запущена", "Запущена"),
        ("Завершена", "Завершена"),
    ]

    name = models.CharField(
        verbose_name="Название рассылки",
        max_length=200,
        help_text="Введите название рассылки",
    )

    clients = models.ManyToManyField(
        Client, verbose_name="Клиенты", help_text="Выберите клиентов для рассылки"
    )

    # Связь с шаблоном сообщения
    message_template = models.ForeignKey(
        MessageTemplate,
        verbose_name="Шаблон сообщения",
        on_delete=models.CASCADE,
        related_name="mailings",
        help_text="Выберите шаблон сообщения для рассылки",
        null=True,
        blank=True,
    )

    start_time = models.DateTimeField(
        verbose_name="Время начала",
        default=timezone.now,
        help_text="Время начала рассылки",
    )

    end_time = models.DateTimeField(
        verbose_name="Время окончания",
        help_text="Время окончания рассылки (обязательно)",
    )

    status = models.CharField(
        verbose_name="Статус",
        max_length=20,
        choices=STATUS_CHOICES,
        default="Создана",
        help_text="Текущий статус рассылки",
    )

    created_at = models.DateTimeField(verbose_name="Дата создания", auto_now_add=True)

    updated_at = models.DateTimeField(verbose_name="Дата обновления", auto_now=True)

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="mailings",
        verbose_name="Владелец",
    )

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"

    def update_status(self):
        """
        Динамически вычисляет и обновляет статус рассылки.
        Вызывается при каждом просмотре рассылки.
        """
        now = timezone.now()

        if now < self.start_time:
            new_status = "Создана"
        elif self.start_time <= now <= self.end_time:
            new_status = "Запущена"
        else:  # now > self.end_time
            new_status = "Завершена"

        if self.status != new_status:
            self.status = new_status
            self.save(update_fields=["status"])


class MailingAttempt(models.Model):
    """Модель попытки рассылки"""

    STATUS_CHOICES = [
        ("Успешно", "Успешно"),
        ("Не успешно", "Не успешно"),
    ]

    mailing = models.ForeignKey(
        Mailing,
        verbose_name="Рассылка",
        on_delete=models.CASCADE,
        related_name="attempts",
    )

    attempt_time = models.DateTimeField(
        verbose_name="Дата и время попытки", auto_now_add=True
    )

    status = models.CharField(
        verbose_name="Статус", max_length=20, choices=STATUS_CHOICES, default="success"
    )

    server_response = models.TextField(
        verbose_name="Ответ почтового сервера",
        blank=True,
        help_text="Ответ сервера при отправке",
    )

    class Meta:
        verbose_name = "Попытка рассылки"
        verbose_name_plural = "Попытки рассылок"
        ordering = ["-attempt_time"]

    def __str__(self):
        return f"Попытка {self.get_status_display()} для {self.mailing.name}"
