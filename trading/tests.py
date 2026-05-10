from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase

from accounts.models import UserProfile

from .models import Portfolio
from .services import TradingError, execute_buy, execute_sell


class TradingServiceTests(TestCase):
	"""Validates buy/sell flow and balance checks for virtual trading."""

	def setUp(self):
		self.user = User.objects.create_user(username="alice", password="password123")
		self.profile = UserProfile.objects.get(user=self.user)

	@patch("trading.services.get_current_price")
	def test_buy_reduces_balance_and_adds_holding(self, mocked_price):
		mocked_price.return_value = Decimal("100.00")

		execute_buy(self.user, "TCS", 10)

		self.profile.refresh_from_db()
		holding = Portfolio.objects.get(user=self.user, stock_symbol="TCS")
		self.assertEqual(self.profile.balance, Decimal("999000.00"))
		self.assertEqual(holding.quantity, 10)

	@patch("trading.services.get_current_price")
	def test_buy_fails_on_insufficient_balance(self, mocked_price):
		mocked_price.return_value = Decimal("500000.00")

		with self.assertRaises(TradingError):
			execute_buy(self.user, "INFY", 3)

	@patch("trading.services.get_current_price")
	def test_sell_increases_balance_and_reduces_holding(self, mocked_price):
		mocked_price.return_value = Decimal("100.00")
		execute_buy(self.user, "RELIANCE", 10)

		mocked_price.return_value = Decimal("150.00")
		execute_sell(self.user, "RELIANCE", 4)

		self.profile.refresh_from_db()
		holding = Portfolio.objects.get(user=self.user, stock_symbol="RELIANCE")
		self.assertEqual(self.profile.balance, Decimal("999600.00"))
		self.assertEqual(holding.quantity, 6)


# Create your tests here.
