"""Serializers for stock data endpoints."""

from rest_framework import serializers


class StockSnapshotSerializer(serializers.Serializer):
    """Serialized response shape for stock snapshots."""

    symbol = serializers.CharField()
    current_price = serializers.DecimalField(max_digits=12, decimal_places=2)
    currency = serializers.CharField()
    line_chart = serializers.ListField()
    candlestick = serializers.ListField()
