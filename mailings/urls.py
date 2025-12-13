from django.urls import path

from . import views

app_name = "mailings"

urlpatterns = [
    # Список рассылок
    path("", views.MailingListView.as_view(), name="list"),
    # Детали рассылки
    path("<int:pk>/", views.MailingDetailView.as_view(), name="detail"),
    # Создание, редактирование, удаление рассылок
    path("create/", views.MailingCreateView.as_view(), name="create"),
    path("<int:pk>/update/", views.MailingUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", views.MailingDeleteView.as_view(), name="delete"),
    # Запуск рассылки
    path("<int:mailing_id>/start/", views.start_mailing_manual, name="start"),
    # Шаблоны сообщений
    path("templates/", views.MessageTemplateListView.as_view(), name="templates"),
    path(
        "templates/create/",
        views.MessageTemplateCreateView.as_view(),
        name="template_create",
    ),
    path(
        "templates/<int:pk>/update/",
        views.MessageTemplateUpdateView.as_view(),
        name="template_update",
    ),
    path(
        "templates/<int:pk>/delete/",
        views.MessageTemplateDeleteView.as_view(),
        name="template_delete",
    ),
    path("attempts/", views.MailingAttemptListView.as_view(), name="attempts"),
]
