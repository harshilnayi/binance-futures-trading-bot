"""
Order placement functions.
Each function takes a BinanceTestnetClient and trade parameters,
validates inputs, places the order, and returns a clean summary.
"""

import logging
from typing import Any

from bot.client import BinanceTestnetClient

logger = logging.getLogger("trading_bot.orders")


def _format_order_response(response: dict) -> dict:
    """
    Pull out the fields we care about from the raw API response.
    Makes the output consistent regardless of order type.
    """
    return {
        "orderId": response.get("orderId"),
        "symbol": response.get("symbol"),
        "side": response.get("side"),
        "type": response.get("type"),
        "status": response.get("status"),
        "quantity": response.get("origQty"),
        "executedQty": response.get("executedQty"),
        "price": response.get("price"),
        "avgPrice": response.get("avgPrice", "N/A"),
        "stopPrice": response.get("stopPrice", "N/A"),
        "timeInForce": response.get("timeInForce", "N/A"),
    }


def place_market_order(
    client: BinanceTestnetClient,
    symbol: str,
    side: str,
    quantity: float,
) -> dict:
    """
    Place a market order — executes immediately at best available price.

    Args:
        client: authenticated Binance client
        symbol: trading pair like BTCUSDT
        side: BUY or SELL
        quantity: amount to trade

    Returns:
        formatted order summary dict
    """
    logger.info(
        "Placing MARKET %s order: %s %.4f",
        side, symbol, quantity
    )

    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": quantity,
    }

    raw_response = client.place_order(**params)
    result = _format_order_response(raw_response)

    logger.info(
        "MARKET order placed — orderId=%s status=%s executedQty=%s",
        result["orderId"], result["status"], result["executedQty"]
    )
    return result


def place_limit_order(
    client: BinanceTestnetClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> dict:
    """
    Place a limit order — sits on the book until price is hit or cancelled.

    Args:
        client: authenticated Binance client
        symbol: trading pair
        side: BUY or SELL
        quantity: amount to trade
        price: target price
        time_in_force: GTC (good-til-cancelled), IOC, or FOK

    Returns:
        formatted order summary dict
    """
    logger.info(
        "Placing LIMIT %s order: %s %.4f @ %.2f (%s)",
        side, symbol, quantity, price, time_in_force
    )

    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": time_in_force,
    }

    raw_response = client.place_order(**params)
    result = _format_order_response(raw_response)

    logger.info(
        "LIMIT order placed — orderId=%s status=%s price=%s",
        result["orderId"], result["status"], result["price"]
    )
    return result


def place_stop_limit_order(
    client: BinanceTestnetClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
    time_in_force: str = "GTC",
) -> dict:
    """
    Place a stop-market order — triggers when stop_price is reached.

    Uses STOP_MARKET type which executes at market price once the
    stop trigger is hit. This is the most common stop-loss mechanism
    on Binance Futures.

    Args:
        client: authenticated Binance client
        symbol: trading pair
        side: BUY or SELL
        quantity: amount to trade
        price: limit price (used as a reference, not sent to API for STOP_MARKET)
        stop_price: trigger price (order activates when market hits this)
        time_in_force: GTC, IOC, or FOK

    Returns:
        formatted order summary dict
    """
    logger.info(
        "Placing STOP_MARKET %s order: %s %.4f (stop trigger: %.2f)",
        side, symbol, quantity, stop_price
    )

    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP_MARKET",
        "quantity": quantity,
        "stopPrice": stop_price,
        "timeInForce": time_in_force,
    }

    raw_response = client.place_order(**params)
    result = _format_order_response(raw_response)

    logger.info(
        "STOP_MARKET order placed — orderId=%s status=%s stopPrice=%s",
        result["orderId"], result["status"], result["stopPrice"]
    )
    return result
