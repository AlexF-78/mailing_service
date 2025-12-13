from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.exceptions import PermissionDenied
import logging

from .models import Profile

logger = logging.getLogger(__name__)


def is_manager(user):
    """Проверяет, является ли пользователь менеджером."""
    if not user or not user.is_authenticated:
        logger.debug("is_manager: user not authenticated or None")
        return False

    try:
        is_manager_result = user.profile.role == "manager"
        logger.debug(f"is_manager({user.username}): role='{user.profile.role}', result={is_manager_result}")
        return is_manager_result
    except Profile.DoesNotExist:
        # Создаем профиль, если его нет
        logger.info(f"Создаем профиль для пользователя {user.username}")
        Profile.objects.create(user=user, role="user")
        return False
    except AttributeError as e:
        logger.error(f"Ошибка в is_manager для {user.username}: {e}")
        return False


def is_owner_or_manager(user, obj):
    """Проверяет, является ли пользователь владельцем объекта или менеджером."""
    is_mgr = is_manager(user)
    is_owner = hasattr(obj, "owner") and obj.owner == user

    logger.debug(f"is_owner_or_manager({user.username}, {obj}): is_manager={is_mgr}, is_owner={is_owner}")

    if is_mgr:
        return True
    return is_owner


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
