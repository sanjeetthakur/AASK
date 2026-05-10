"""URL routes for authentication and dashboard."""

from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .views import DashboardView, ProfileAPIView, RegisterAPIView, RegisterPageView


urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
    path("register/", RegisterPageView.as_view(), name="register"),
    path("login/", LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("api/register/", RegisterAPIView.as_view(), name="api-register"),
    path("api/profile/", ProfileAPIView.as_view(), name="api-profile"),
]
