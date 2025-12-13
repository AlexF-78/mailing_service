from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from clients.models import Client
from .models import Mailing, MessageTemplate
from users.permissions import is_manager


class MessageTemplateForm(forms.ModelForm):
    """Форма для шаблона сообщения."""

    class Meta:
        model = MessageTemplate
        fields = ["subject", "body"]
        widgets = {
            "subject": forms.TextInput(attrs={"class": "form-control", "placeholder": "Введите тему письма"}),
            "body": forms.Textarea(attrs={"class": "form-control", "rows": 5, "placeholder": "Введите текст письма"}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)


class MailingForm(forms.ModelForm):
    """Форма для рассылки."""

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        # Фильтруем клиентов по владельцу
        if self.user and not is_manager(self.user):
            self.fields["clients"].queryset = Client.objects.filter(owner=self.user)
        else:
            self.fields["clients"].queryset = Client.objects.all()

        # Фильтруем шаблоны сообщений
        if self.user and not is_manager(self.user):
            self.fields["message_template"].queryset = MessageTemplate.objects.filter(
                owner=self.user
            )
        else:
            self.fields["message_template"].queryset = MessageTemplate.objects.all()

        # Делаем поле необязательным
        self.fields["message_template"].required = False

        self.fields["start_time"].widget = forms.DateTimeInput(
            attrs={
                "class": "form-control",
                "type": "datetime-local",
                "placeholder": "Выберите дату и время начала"
            }
        )
        self.fields["end_time"].widget = forms.DateTimeInput(
            attrs={
                "class": "form-control",
                "type": "datetime-local",
                "placeholder": "Выберите дату и время окончания"
            }
        )

    class Meta:
        model = Mailing
        fields = ["name", "clients", "message_template", "start_time", "end_time"]
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Введите название рассылки"
            }),
            "clients": forms.SelectMultiple(attrs={
                "class": "form-control",
                "size": "5"
            }),
            "message_template": forms.Select(attrs={
                "class": "form-control"
            }),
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
