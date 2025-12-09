from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.exceptions import PermissionDenied

from .models import Profile


def is_manager(user):
    """Проверяет, является ли пользователь менеджером."""
    if not user.is_authenticated:
        return False

    try:
        return user.profile.role == "manager"
    except Profile.DoesNotExist:
        # Создаем профиль, если его нет
        Profile.objects.create(user=user, role="user")
        return False


def is_owner_or_manager(user, obj):
    """Проверяет, является ли пользователь владельцем объекта или менеджером."""
    if is_manager(user):
        return True
    return hasattr(obj, "owner") and obj.owner == user


class OwnerOrManagerRequiredMixin(UserPassesTestMixin):
    """Миксин для проверки, что пользователь - владелец или менеджер."""

    def test_func(self):
        obj = self.get_object()
        return is_owner_or_manager(self.request.user, obj)

    def handle_no_permission(self):
        raise PermissionDenied("У вас нет прав для доступа к этому объекту.")


class ManagerRequiredMixin(UserPassesTestMixin):
    """Миксин для проверки, что пользователь - менеджер."""

    def test_func(self):
        return is_manager(self.request.user)

    def handle_no_permission(self):
        raise PermissionDenied("Только менеджеры имеют доступ к этой странице.")


def check_owner_or_manager(user, obj):
    """Декоратор для проверки прав в функциях."""
    if not is_owner_or_manager(user, obj):
        raise PermissionDenied("У вас нет прав для доступа к этому объекту.")
    return True
