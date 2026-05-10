from django.db import models
from django.contrib.auth.models import User


class Portfolio(models.Model):
	"""Stores user holdings by stock symbol."""

	user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="holdings")
	stock_symbol = models.CharField(max_length=20)
	quantity = models.PositiveIntegerField(default=0)

	class Meta:
		unique_together = ("user", "stock_symbol")

	def __str__(self):
		return f"{self.user.username}: {self.stock_symbol} ({self.quantity})"


class StockTransaction(models.Model):
	"""Stores buy/sell transaction history."""

	BUY = "BUY"
	SELL = "SELL"
	TX_TYPES = [(BUY, "Buy"), (SELL, "Sell")]

	user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="transactions")
	stock_symbol = models.CharField(max_length=20)
	quantity = models.PositiveIntegerField()
	price = models.DecimalField(max_digits=12, decimal_places=2)
	type = models.CharField(max_length=4, choices=TX_TYPES)
	timestamp = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["-timestamp"]

	def __str__(self):
		return f"{self.user.username} {self.type} {self.stock_symbol} x{self.quantity}"


class Watchlist(models.Model):
	"""Optional watchlist for tracking symbols of interest."""

	user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="watchlist_items")
	stock_symbol = models.CharField(max_length=20)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = ("user", "stock_symbol")

	def __str__(self):
		return f"{self.user.username} -> {self.stock_symbol}"

# Create your models here.
