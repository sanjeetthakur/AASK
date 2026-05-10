"""URL routes for trading APIs and portfolio page."""

from django.urls import path

from .views import (
    BuyStockAPIView,
    LeaderboardAPIView,
    PortfolioAPIView,
    PortfolioPageView,
    SellStockAPIView,
    WatchlistAPIView,
)


urlpatterns = [
    path("portfolio/", PortfolioPageView.as_view(), name="portfolio-page"),
    path("api/buy/", BuyStockAPIView.as_view(), name="api-buy"),
    path("api/sell/", SellStockAPIView.as_view(), name="api-sell"),
    path("api/portfolio/", PortfolioAPIView.as_view(), name="api-portfolio"),
    path("api/watchlist/", WatchlistAPIView.as_view(), name="api-watchlist"),
    path("api/leaderboard/", LeaderboardAPIView.as_view(), name="api-leaderboard"),
]
