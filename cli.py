#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet trading bot.
Supports MARKET, LIMIT, and STOP_LIMIT orders via command-line arguments.

Usage:
    python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
    python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.5 --price 4000
    python cli.py order --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 99000 --stop-price 99500
"""

import argparse
import os
import sys

from bot.client import BinanceTestnetClient, BinanceAPIError
from bot.orders import place_market_order, place_limit_order, place_stop_limit_order
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
)
from bot.logging_config import setup_logging


def print_separator(char: str = "-", length: int = 50):
    print(char * length)


def print_order_request(symbol: str, side: str, order_type: str,
                        quantity: float, price: float = None,
                        stop_price: float = None):
    """Print a summary of what we're about to send."""
    print_separator("=")
    print("  ORDER REQUEST SUMMARY")
    print_separator("=")
    print(f"  Symbol      : {symbol}")
    print(f"  Side        : {side}")
    print(f"  Type        : {order_type}")
    print(f"  Quantity    : {quantity}")
    if price is not None:
        print(f"  Price       : {price}")
    if stop_price is not None:
        print(f"  Stop Price  : {stop_price}")
    print_separator("-")


def print_order_response(result: dict):
    """Print the API response in a readable format."""
    print()
    print_separator("=")
    print("  ORDER RESPONSE")
    print_separator("=")
    print(f"  Order ID    : {result['orderId']}")
    print(f"  Symbol      : {result['symbol']}")
    print(f"  Side        : {result['side']}")
    print(f"  Type        : {result['type']}")
    print(f"  Status      : {result['status']}")
    print(f"  Quantity    : {result['quantity']}")
    print(f"  Executed    : {result['executedQty']}")
    price_val = result.get("price", "")
    if price_val and price_val not in ("0", "0.00", "0.00000000"):
        print(f"  Price       : {price_val}")
    avg_val = result.get("avgPrice", "")
    if avg_val and avg_val not in ("N/A", "0", "0.00", "0.00000000"):
        print(f"  Avg Price   : {avg_val}")
    stop_val = result.get("stopPrice", "")
    if stop_val and stop_val not in ("N/A", "0", "0.00", "0.00000000"):
        print(f"  Stop Price  : {stop_val}")
    tif_val = result.get("timeInForce", "")
    if tif_val and tif_val != "N/A":
        print(f"  Time-In-Force: {tif_val}")
    print_separator("-")
    print()
    print("  >> Order placed successfully!")
    print()


def build_parser() -> argparse.ArgumentParser:
    """Set up the argument parser with the 'order' subcommand."""
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot — place orders via CLI.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Market buy 0.001 BTC
  python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit sell 0.5 ETH at $4000
  python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.5 --price 4000

  # Stop-limit sell (triggers limit at 99000 when price drops to 99500)
  python cli.py order --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 99000 --stop-price 99500
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    order_parser = subparsers.add_parser("order", help="Place a new order")

    order_parser.add_argument(
        "--symbol", required=True,
        help="Trading pair symbol (e.g., BTCUSDT, ETHUSDT)"
    )
    order_parser.add_argument(
        "--side", required=True,
        help="Order side: BUY or SELL"
    )
    order_parser.add_argument(
        "--type", required=True, dest="order_type",
        help="Order type: MARKET, LIMIT, or STOP_LIMIT"
    )
    order_parser.add_argument(
        "--quantity", required=True,
        help="Order quantity (e.g., 0.001 for BTC)"
    )
    order_parser.add_argument(
        "--price", default=None,
        help="Limit price — required for LIMIT orders"
    )
    order_parser.add_argument(
        "--stop-price", default=None, dest="stop_price",
        help="Stop/trigger price — required for STOP_LIMIT (stop-market) orders"
    )
    order_parser.add_argument(
        "--tif", default="GTC", dest="time_in_force",
        help="Time in force: GTC (default), IOC, or FOK"
    )

    return parser


def run_order(args):
    """Validate inputs, build the client, and place the order."""
    logger = setup_logging()

    # --- validate all inputs up front ---
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValueError as e:
        logger.error("Validation error: %s", e)
        print(f"\n  [ERROR] {e}\n")
        sys.exit(1)

    # --- load API credentials from environment ---
    api_key = os.environ.get("BINANCE_TESTNET_API_KEY", "")
    api_secret = os.environ.get("BINANCE_TESTNET_API_SECRET", "")

    if not api_key or not api_secret:
        msg = (
            "Missing API credentials. Set these environment variables:\n"
            "  BINANCE_TESTNET_API_KEY=your_key\n"
            "  BINANCE_TESTNET_API_SECRET=your_secret\n\n"
            "Get testnet credentials at: https://testnet.binancefuture.com"
        )
        logger.error(msg)
        print(f"\n  [ERROR] {msg}\n")
        sys.exit(1)

    # --- create client ---
    try:
        client = BinanceTestnetClient(api_key, api_secret)
    except ValueError as e:
        logger.error("Client setup error: %s", e)
        print(f"\n  [ERROR] {e}\n")
        sys.exit(1)

    # --- print order summary ---
    print_order_request(symbol, side, order_type, quantity, price, stop_price)

    # --- place the order ---
    try:
        if order_type == "MARKET":
            result = place_market_order(client, symbol, side, quantity)
        elif order_type == "LIMIT":
            result = place_limit_order(
                client, symbol, side, quantity, price, args.time_in_force
            )
        elif order_type == "STOP_LIMIT":
            result = place_stop_limit_order(
                client, symbol, side, quantity, price, stop_price, args.time_in_force
            )
        else:
            # shouldn't reach here after validation, but just in case
            print(f"\n  [ERROR] Unsupported order type: {order_type}\n")
            sys.exit(1)

        print_order_response(result)
        logger.info("Order completed successfully — orderId=%s", result["orderId"])

    except BinanceAPIError as e:
        logger.error("Binance API error: %s", e)
        print(f"\n  [API ERROR] {e}\n")
        sys.exit(2)

    except ConnectionError as e:
        logger.error("Connection failure: %s", e)
        print(f"\n  [NETWORK ERROR] {e}\n")
        sys.exit(2)

    except TimeoutError as e:
        logger.error("Request timeout: %s", e)
        print(f"\n  [TIMEOUT] {e}\n")
        sys.exit(2)

    except Exception as e:
        logger.exception("Unexpected error placing order")
        print(f"\n  [ERROR] Unexpected error: {e}\n")
        sys.exit(2)


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(0)

    if args.command == "order":
        run_order(args)


if __name__ == "__main__":
    main()
