from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.generic import (CreateView, DeleteView, DetailView, ListView,
                                  TemplateView, UpdateView)

from clients.models import Client
from users.permissions import OwnerOrManagerRequiredMixin, is_manager

from .forms import MailingForm, MessageTemplateForm
from .models import Mailing, MessageTemplate
from .services import send_mailing_manual


class HomeView(TemplateView):
    """Главная страница со статистикой"""

    template_name = "mailings/home.html"

    @method_decorator(cache_page(60 * 5))  # Кешировать на 5 минут
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Фильтруем по владельцу для обычных пользователей
        if self.request.user.is_authenticated and not is_manager(self.request.user):
            mailings_queryset = Mailing.objects.filter(owner=self.request.user)
            clients_queryset = Client.objects.filter(owner=self.request.user)
        else:
            mailings_queryset = Mailing.objects.all()
            clients_queryset = Client.objects.all()

        # 1. Общее количество всех созданных рассылок
        total_mailings = mailings_queryset.count()

        # 2. Количество активных рассылок
        now = timezone.now()
        active_mailings = mailings_queryset.filter(
            start_time__lte=now,
            end_time__gte=now,
            status="started",  # Статус 'Запущена'
        ).count()

        # 3. Количество уникальных получателей
        unique_clients = clients_queryset.count()

        context.update(
            {
                "total_mailings": total_mailings,
                "active_mailings": active_mailings,
                "unique_clients": unique_clients,
            }
        )

        return context


class MailingListView(LoginRequiredMixin, ListView):
    """Список рассылок."""

    model = Mailing
    template_name = "mailings/mailing_list.html"
    context_object_name = "mailings"
    paginate_by = 20

    def get_queryset(self):
        """Фильтруем рассылки: пользователи видят только свои, менеджеры видят все."""
        queryset = super().get_queryset()
        if not is_manager(self.request.user):
            queryset = queryset.filter(owner=self.request.user)
        return queryset


class MailingDetailView(LoginRequiredMixin, OwnerOrManagerRequiredMixin, DetailView):
    model = Mailing
    template_name = "mailings/mailing_detail.html"
    context_object_name = "mailing"

    def get_object(self, queryset=None):
        """
        Автоматически вызывается при открытии страницы рассылки.
        Обновляет статус перед отображением.
        """
        obj = super().get_object(queryset)
        obj.update_status()  # ← пересчёт и сохранение статуса
        return obj


class MailingCreateView(LoginRequiredMixin, CreateView):
    """Создание новой рассылки."""

    model = Mailing
    form_class = MailingForm
    template_name = "mailings/mailing_form.html"
    success_url = reverse_lazy("mailings:list")

    def get_form_kwargs(self):
        """Передаем пользователя в форму для фильтрации клиентов."""
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        """При создании рассылки автоматически устанавливаем владельца."""
        form.instance.owner = self.request.user
        return super().form_valid(form)


class MailingUpdateView(LoginRequiredMixin, OwnerOrManagerRequiredMixin, UpdateView):
    """Редактирование рассылки."""

    model = Mailing
    form_class = MailingForm
    template_name = "mailings/mailing_form.html"
    success_url = reverse_lazy("mailings:list")

    def get_form_kwargs(self):
        """Передаем пользователя в форму для фильтрации клиентов."""
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs


class MailingDeleteView(LoginRequiredMixin, OwnerOrManagerRequiredMixin, DeleteView):
    """Удаление рассылки."""

    model = Mailing
    template_name = "mailings/mailing_confirm_delete.html"
    success_url = reverse_lazy("mailings:list")
    context_object_name = "mailing"


class MessageTemplateListView(LoginRequiredMixin, ListView):
    """Список шаблонов сообщений."""

    model = MessageTemplate
    template_name = "mailings/messagetemplate_list.html"
    context_object_name = "templates"
    paginate_by = 20


class MessageTemplateCreateView(LoginRequiredMixin, CreateView):
    """Создание шаблона сообщения."""

    model = MessageTemplate
    form_class = MessageTemplateForm
    template_name = "mailings/messagetemplate_form.html"
    success_url = reverse_lazy("mailings:templates")


class MessageTemplateUpdateView(LoginRequiredMixin, UpdateView):
    """Редактирование шаблона сообщения."""

    model = MessageTemplate
    form_class = MessageTemplateForm
    template_name = "mailings/messagetemplate_form.html"
    success_url = reverse_lazy("mailings:templates")


class MessageTemplateDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление шаблона сообщения."""

    model = MessageTemplate
    template_name = "mailings/messagetemplate_confirm_delete.html"
    success_url = reverse_lazy("mailings:templates")
    context_object_name = "template"


def start_mailing_manual(request, mailing_id):
    """
    Ручной запуск рассылки через интерфейс
    """
    mailing = get_object_or_404(Mailing, id=mailing_id)

    # Проверяем права доступа
    if not is_manager(request.user) and mailing.owner != request.user:
        messages.error(request, "У вас нет прав для запуска этой рассылки.")
        return redirect("mailing_detail", pk=mailing_id)

    # Отправляем рассылку
    result = send_mailing_manual(mailing_id)

    if result["success"]:
        messages.success(request, f"Рассылка запущена! {result['message']}")
    else:
        messages.error(request, f"Ошибка: {result['error']}")

    # Возвращаем на страницу рассылки
    return redirect("mailing_detail", pk=mailing_id)
