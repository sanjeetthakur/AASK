"""Root URL configuration for AASK."""

from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("accounts.urls")),
    path("", include("trading.urls")),
    path("", include("stocks.urls")),
    path("", include("ai_module.urls")),
    path("", include("chatbot.urls")),
]
