from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Client, Mailing, MessageTemplate


class MessageTemplateForm(forms.ModelForm):
    """Форма для шаблона сообщения."""

    class Meta:
        model = MessageTemplate
        fields = ["subject", "body"]
        widgets = {
            "subject": forms.TextInput(attrs={"class": "form-control"}),
            "body": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
        }


class MailingForm(forms.ModelForm):
    """Форма для рассылки."""

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        # Фильтруем клиентов по владельцу
        if user and not user.profile.is_manager:
            self.fields["clients"].queryset = Client.objects.filter(owner=user)
        else:
            self.fields["clients"].queryset = Client.objects.all()

        # Фильтруем шаблоны сообщений
        self.fields["message_template"].queryset = MessageTemplate.objects.all()

        # Делаем поле необязательным
        self.fields["message_template"].required = False

    class Meta:
        model = Mailing
        fields = ["name", "clients", "message_template", "start_time", "end_time"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "clients": forms.SelectMultiple(attrs={"class": "form-control"}),
            "message_template": forms.Select(attrs={"class": "form-control"}),
            "start_time": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"}
            ),
            "end_time": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"}
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")

        if start_time and end_time:
            # Проверка, что start_time не в прошлом
            if start_time < timezone.now():
                raise ValidationError(
                    {"start_time": "Время начала не может быть в прошлом."}
                )

            # Проверка, что start_time раньше end_time
            if start_time >= end_time:
                raise ValidationError(
                    {"end_time": "Время окончания должно быть позже времени начала."}
                )

        return cleaned_data
