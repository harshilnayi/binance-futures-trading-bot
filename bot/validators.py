"""
Input validators for trade parameters.
Each function raises ValueError with a descriptive message on bad input.
"""

import re

# symbols listed on Binance Futures are always uppercase alphanumeric
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{2,20}$")

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}


def validate_symbol(symbol: str) -> str:
    """
    Check that the trading symbol looks reasonable.
    Converts to uppercase automatically for convenience.
    """
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        raise ValueError(
            f"Invalid symbol '{symbol}'. "
            "Expected uppercase alphanumeric like BTCUSDT, ETHUSDT, etc."
        )
    return symbol


def validate_side(side: str) -> str:
    """Ensure side is BUY or SELL."""
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(
            f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}"
        )
    return side


def validate_order_type(order_type: str) -> str:
    """
    Normalise and check the order type.
    Accepts 'stop_limit', 'STOP_LIMIT', 'stop-limit' etc.
    """
    order_type = order_type.strip().upper().replace("-", "_")
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}"
        )
    return order_type


def validate_quantity(quantity: str) -> float:
    """Parse quantity and make sure it's a positive number."""
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise ValueError(f"Quantity must be a number, got '{quantity}'")

    if qty <= 0:
        raise ValueError(f"Quantity must be positive, got {qty}")
    return qty


def validate_price(price: str, order_type: str) -> float | None:
    """
    Price is mandatory for LIMIT orders.
    Returns None for MARKET and STOP_LIMIT if price wasn't provided.
    """
    if price is None:
        if order_type == "LIMIT":
            raise ValueError(f"Price is required for {order_type} orders")
        return None

    try:
        p = float(price)
    except (ValueError, TypeError):
        raise ValueError(f"Price must be a number, got '{price}'")

    if p <= 0:
        raise ValueError(f"Price must be positive, got {p}")
    return p


def validate_stop_price(stop_price: str, order_type: str) -> float | None:
    """
    Stop price is only needed for STOP_LIMIT orders.
    Returns None for other order types.
    """
    if stop_price is None:
        if order_type == "STOP_LIMIT":
            raise ValueError("Stop price is required for STOP_LIMIT orders")
        return None

    try:
        sp = float(stop_price)
    except (ValueError, TypeError):
        raise ValueError(f"Stop price must be a number, got '{stop_price}'")

    if sp <= 0:
        raise ValueError(f"Stop price must be positive, got {sp}")
    return sp
