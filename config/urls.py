from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

from mailings.views import HomeView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", HomeView.as_view(), name="home"),
    path("clients/", include("clients.urls")),
    path("mailings/", include("mailings.urls")),
    path("users/", include("users.urls")),
    path("login/", RedirectView.as_view(url="/users/login/", permanent=False), name="login"),
    path("logout/", RedirectView.as_view(url="/users/logout/", permanent=False)),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
