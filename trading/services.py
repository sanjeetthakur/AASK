"""Business logic for virtual stock trading transactions."""

from decimal import Decimal

from django.db import transaction

from accounts.models import UserProfile
from stocks.services import get_current_price

from .models import Portfolio, StockTransaction


class TradingError(Exception):
    """Raised when a trade request is invalid."""


def _normalize_symbol(symbol: str) -> str:
    return symbol.strip().upper()


@transaction.atomic
def execute_buy(user, stock_symbol: str, quantity: int) -> StockTransaction:
    """Execute a buy order with wallet and holdings updates."""
    if quantity <= 0:
        raise TradingError("Quantity must be greater than zero")

    symbol = _normalize_symbol(stock_symbol)
    price = get_current_price(symbol)
    total_cost = price * Decimal(quantity)

    profile = UserProfile.objects.select_for_update().get(user=user)
    if profile.balance < total_cost:
        raise TradingError("Insufficient balance for this purchase")

    holding, _ = Portfolio.objects.select_for_update().get_or_create(
        user=user,
        stock_symbol=symbol,
        defaults={"quantity": 0},
    )

    profile.balance -= total_cost
    holding.quantity += quantity
    profile.save(update_fields=["balance"])
    holding.save(update_fields=["quantity"])

    return StockTransaction.objects.create(
        user=user,
        stock_symbol=symbol,
        quantity=quantity,
        price=price,
        type=StockTransaction.BUY,
    )


@transaction.atomic
def execute_sell(user, stock_symbol: str, quantity: int) -> StockTransaction:
    """Execute a sell order with quantity checks and wallet credit."""
    if quantity <= 0:
        raise TradingError("Quantity must be greater than zero")

    symbol = _normalize_symbol(stock_symbol)
    price = get_current_price(symbol)
    total_credit = price * Decimal(quantity)

    profile = UserProfile.objects.select_for_update().get(user=user)
    holding = Portfolio.objects.select_for_update().filter(
        user=user,
        stock_symbol=symbol,
    ).first()

    if not holding or holding.quantity < quantity:
        raise TradingError("Not enough holdings to sell")

    holding.quantity -= quantity
    profile.balance += total_credit
    profile.save(update_fields=["balance"])

    if holding.quantity == 0:
        holding.delete()
    else:
        holding.save(update_fields=["quantity"])

    return StockTransaction.objects.create(
        user=user,
        stock_symbol=symbol,
        quantity=quantity,
        price=price,
        type=StockTransaction.SELL,
    )
