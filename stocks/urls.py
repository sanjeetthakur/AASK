"""URL routes for stock data pages and APIs."""

from django.urls import path

from .views import StockDetailAPIView, StockSearchPageView


urlpatterns = [
    path("stocks/", StockSearchPageView.as_view(), name="stock-search"),
    path("api/stocks/<str:symbol>/", StockDetailAPIView.as_view(), name="api-stock-detail"),
]
