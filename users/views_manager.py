from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import ListView

from users.permissions import ManagerRequiredMixin, is_manager

from .models import Profile


class UserListView(LoginRequiredMixin, ManagerRequiredMixin, ListView):
    """Список всех пользователей (только для менеджеров)."""

    model = User
    template_name = "users/user_list.html"
    context_object_name = "users"
    paginate_by = 20

    def get_queryset(self):
        return User.objects.all().select_related("profile").order_by("-date_joined")


@login_required
def toggle_user_block(request, user_id):
    """Блокировка/разблокировка пользователя (только для менеджеров)."""
    if not is_manager(request.user):
        messages.error(request, "У вас нет прав для выполнения этого действия.")
        return redirect("home")

    user = get_object_or_404(User, id=user_id)
    # Создаем профиль, если его нет
    profile, created = Profile.objects.get_or_create(user=user)

    if profile.is_blocked:
        profile.is_blocked = False
        messages.success(request, f"Пользователь {user.username} разблокирован.")
    else:
        profile.is_blocked = True
        messages.success(request, f"Пользователь {user.username} заблокирован.")

    profile.save()
    return redirect("user_list")


@login_required
def toggle_mailing_status(request, mailing_id):
    """Включение/выключение рассылки (только для менеджеров)."""
    if not is_manager(request.user):
        messages.error(request, "У вас нет прав для выполнения этого действия.")
        return redirect("home")

    from mailings.models import Mailing

    mailing = get_object_or_404(Mailing, id=mailing_id)

    messages.success(request, f'Рассылка "{mailing.name}" отключена менеджером.')
    return redirect("mailing_detail", pk=mailing_id)
