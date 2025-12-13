from django.contrib import admin, messages

from .models import Mailing, MailingAttempt, MessageTemplate
from .services import send_mailing_manual


@admin.register(MessageTemplate)
class MessageTemplateAdmin(admin.ModelAdmin):
    list_display = ["subject", "created_at"]
    search_fields = ["subject", "body"]


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    list_display = ["name", "status", "start_time", "end_time", "created_at"]
    list_filter = ["status", "created_at"]
    search_fields = ["name"]
    filter_horizontal = ["clients"]
    actions = ["start_selected_mailings"]

    def start_selected_mailings(self, request, queryset):
        """
        Кастомное действие для ручного запуска выбранных рассылок.
        """
        success_count = 0
        error_count = 0

        for mailing in queryset:
            result = send_mailing_manual(mailing.id)
            if result["success"]:
                success_count += 1
                self.message_user(
                    request,
                    f"Рассылка '{mailing.name}': {result['message']}",
                    messages.SUCCESS,
                )
            else:
                error_count += 1
                self.message_user(
                    request,
                    f"Рассылка '{mailing.name}': {result['error']}",
                    messages.ERROR,
                )

        # Итоговое сообщение
        if success_count > 0:
            self.message_user(
                request, f"Успешно запущено рассылок: {success_count}", messages.SUCCESS
            )
        if error_count > 0:
            self.message_user(
                request,
                f"Не удалось запустить рассылок: {error_count}",
                messages.WARNING,
            )

    start_selected_mailings.short_description = "Запустить выбранные рассылки"


@admin.register(MailingAttempt)
class MailingAttemptAdmin(admin.ModelAdmin):
    list_display = ["mailing", "status", "attempt_time"]
    list_filter = ["status", "attempt_time"]
    readonly_fields = ["attempt_time"]
