from django.urls import path

from .views import ChatbotAPIView

urlpatterns = [
    path(
        "chatbot/ask/",
        ChatbotAPIView.as_view(),
        name="chatbot-ask"
    ),
]