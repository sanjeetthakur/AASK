from decimal import Decimal

from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
	"""Stores virtual account details for each user."""

	user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
	balance = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal("1000000.00"))

	def __str__(self):
		return f"{self.user.username} - {self.balance}"

# Create your models here.
