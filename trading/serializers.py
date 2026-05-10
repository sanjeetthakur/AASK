"""Serializers for trading endpoints and dashboard payloads."""

from rest_framework import serializers

from .models import Portfolio, StockTransaction, Watchlist


class TradeRequestSerializer(serializers.Serializer):
    """Input serializer for buy and sell requests."""

    stock_symbol = serializers.CharField(max_length=20)
    quantity = serializers.IntegerField(min_value=1)


class PortfolioSerializer(serializers.ModelSerializer):
    """Serializer for holdings output."""

    class Meta:
        model = Portfolio
        fields = ["stock_symbol", "quantity"]


class StockTransactionSerializer(serializers.ModelSerializer):
    """Serializer for transaction history output."""

    class Meta:
        model = StockTransaction
        fields = ["stock_symbol", "quantity", "price", "type", "timestamp"]


class WatchlistSerializer(serializers.ModelSerializer):
    """Serializer for watchlist items."""

    class Meta:
        model = Watchlist
        fields = ["id", "stock_symbol", "created_at"]
