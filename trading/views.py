"""Views for trading APIs and portfolio UI."""

from decimal import Decimal

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import F, Sum
from django.views.generic import TemplateView
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import UserProfile
from stocks.services import get_current_price

from .models import Portfolio, StockTransaction, Watchlist
from .serializers import (
	StockTransactionSerializer,
	TradeRequestSerializer,
	WatchlistSerializer,
)
from .services import TradingError, execute_buy, execute_sell


class BuyStockAPIView(APIView):
	"""Buy stock from user's virtual wallet."""

	def post(self, request):
		serializer = TradeRequestSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		data = serializer.validated_data
		try:
			tx = execute_buy(request.user, data["stock_symbol"], data["quantity"])
		except TradingError as exc:
			return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
		return Response(
			{"message": "Buy order executed", "transaction": StockTransactionSerializer(tx).data},
			status=status.HTTP_201_CREATED,
		)


class SellStockAPIView(APIView):
	"""Sell stock holdings and credit user's virtual wallet."""

	def post(self, request):
		serializer = TradeRequestSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		data = serializer.validated_data
		try:
			tx = execute_sell(request.user, data["stock_symbol"], data["quantity"])
		except TradingError as exc:
			return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
		return Response(
			{"message": "Sell order executed", "transaction": StockTransactionSerializer(tx).data},
			status=status.HTTP_201_CREATED,
		)


class PortfolioAPIView(APIView):
	"""Return holdings, investment, live value, and profit/loss summary."""

	def get(self, request):
		holdings = Portfolio.objects.filter(user=request.user).order_by("stock_symbol")
		transactions = StockTransaction.objects.filter(user=request.user)
		profile = UserProfile.objects.get(user=request.user)

		invested_raw = (
			transactions.filter(type=StockTransaction.BUY).aggregate(
				total=Sum(F("quantity") * F("price"))
			)["total"]
			or Decimal("0")
		)

		current_value = Decimal("0")
		holding_rows = []
		for holding in holdings:
			current_price = get_current_price(holding.stock_symbol)
			market_value = current_price * Decimal(holding.quantity)
			current_value += market_value
			holding_rows.append(
				{
					"stock_symbol": holding.stock_symbol,
					"quantity": holding.quantity,
					"current_price": current_price,
					"market_value": market_value,
				}
			)

		profit_loss = (profile.balance + current_value) - Decimal("1000000")

		payload = {
			"balance": profile.balance,
			"total_investment": invested_raw,
			"current_value": current_value,
			"profit_loss": profit_loss,
			"holdings": holding_rows,
			"transaction_history": StockTransactionSerializer(transactions, many=True).data,
		}
		return Response(payload)


class WatchlistAPIView(APIView):
	"""Add and list watchlist symbols for the user."""

	def get(self, request):
		items = Watchlist.objects.filter(user=request.user).order_by("-created_at")
		return Response(WatchlistSerializer(items, many=True).data)

	def post(self, request):
		symbol = request.data.get("stock_symbol", "").strip().upper()
		if not symbol:
			return Response({"detail": "stock_symbol is required"}, status=status.HTTP_400_BAD_REQUEST)
		item, created = Watchlist.objects.get_or_create(user=request.user, stock_symbol=symbol)
		return Response(
			WatchlistSerializer(item).data,
			status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
		)


class LeaderboardAPIView(APIView):
	"""Ranks users by remaining wallet balance as a simple leaderboard MVP."""

	def get(self, request):
		top_profiles = UserProfile.objects.select_related("user").order_by("-balance")[:10]
		rows = [
			{
				"username": profile.user.username,
				"balance": profile.balance,
			}
			for profile in top_profiles
		]
		return Response(rows)


class PortfolioPageView(LoginRequiredMixin, TemplateView):
	"""Portfolio dashboard template page."""

	template_name = "portfolio.html"


# Create your views here.
