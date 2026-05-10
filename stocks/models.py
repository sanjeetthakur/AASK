from django.db import models


class StockDataCache(models.Model):
	"""Optional persisted cache for stock metadata."""

	symbol = models.CharField(max_length=20, unique=True)
	last_price = models.DecimalField(max_digits=12, decimal_places=2)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self):
		return self.symbol

# Create your models here.
