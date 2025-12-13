from django.contrib.auth import views as auth_views
from django.urls import path

from . import views, views_manager

app_name = "users"

urlpatterns = [
    # Регистрация и аутентификация
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    # Восстановление пароля (используем встроенные представления Django)
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="users/password_reset.html",
            email_template_name="users/password_reset_email.html",
            subject_template_name="users/password_reset_subject.txt",
            success_url="/users/password-reset/done/",
        ),
        name="password_reset",
    ),
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="users/password_reset_done.html"
        ),
        name="password_reset_done",
    ),
    path(
        "password-reset-confirm/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="users/password_reset_confirm.html",
            success_url="/users/password-reset-complete/",
        ),
        name="password_reset_confirm",
    ),
    path(
        "password-reset-complete/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="users/password_reset_complete.html"
        ),
        name="password_reset_complete",
    ),
    # Менеджерские функции
    path("manager/users/", views_manager.UserListView.as_view(), name="user_list"),
    path(
        "manager/users/<int:user_id>/toggle-block/",
        views_manager.toggle_user_block,
        name="toggle_user_block",
    ),
    path(
        "manager/mailings/<int:mailing_id>/toggle-status/",
        views_manager.toggle_mailing_status,
        name="toggle_mailing_status",
    ),
    path("profile/", views.profile_view, name="profile"),
]
