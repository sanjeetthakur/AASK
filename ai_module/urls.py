"""URL routes for AI analysis endpoints."""

from django.urls import path

from .views import AIAnalysisAPIView


urlpatterns = [
    path("api/ai-analysis/<str:symbol>/", AIAnalysisAPIView.as_view(), name="api-ai-analysis"),
]
