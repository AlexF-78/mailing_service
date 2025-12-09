from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import redirect, render

from .forms import CustomUserCreationForm
from .models import Profile


def register_view(request):
    """Представление для регистрации нового пользователя."""
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.is_active = True
            user.save()

            messages.success(request, "Регистрация успешна! Теперь вы можете войти.")
            return redirect("login")
    else:
        form = CustomUserCreationForm()

    return render(request, "users/register.html", {"form": form})


def login_view(request):
    """Представление для входа в систему."""
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()

            # Получаем или создаем профиль
            profile, created = Profile.objects.get_or_create(user=user)

            # Проверяем, не заблокирован ли пользователь
            if profile.is_blocked:
                messages.error(
                    request, "Ваш аккаунт заблокирован. Обратитесь к администратору."
                )
                return redirect("login")

            login(request, user)
            messages.success(request, f"Добро пожаловать, {user.username}!")
            return redirect("home")
    else:
        form = AuthenticationForm()

    return render(request, "users/login.html", {"form": form})


@login_required
def logout_view(request):
    """Представление для выхода из системы."""
    logout(request)
    messages.success(request, "Вы успешно вышли из системы.")
    return redirect("home")
