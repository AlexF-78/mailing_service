from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from .models import Profile


class ProfileInline(admin.StackedInline):
    """Инлайн для отображения профиля в админке пользователя."""

    model = Profile
    can_delete = False
    verbose_name_plural = "Профиль"
    fk_name = "user"


class CustomUserAdmin(UserAdmin):
    """Кастомный админ для User с отображением Profile."""

    inlines = (ProfileInline,)
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "get_role",
        "is_active",
        "is_staff",
    )
    list_select_related = ("profile",)

    def get_role(self, instance):
        return instance.profile.get_role_display()

    get_role.short_description = "Роль"

    def get_inline_instances(self, request, obj=None):
        if not obj:
            return list()
        return super().get_inline_instances(request, obj)


class ProfileAdmin(admin.ModelAdmin):
    """Админка для модели Profile."""

    list_display = ("user", "role", "email_confirmed", "is_blocked", "created_at")
    list_filter = ("role", "email_confirmed", "is_blocked", "created_at")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (None, {"fields": ("user", "role")}),
        ("Статусы", {"fields": ("email_confirmed", "is_blocked")}),
        ("Даты", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )


# Перерегистрируем UserAdmin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

# Зарегистрируем ProfileAdmin
admin.site.register(Profile, ProfileAdmin)
