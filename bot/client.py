"""
Binance Futures Testnet client.
Handles request signing, API communication, and response parsing.
"""

import hashlib
import hmac
import logging
import time
from typing import Any
from urllib.parse import urlencode

import requests

logger = logging.getLogger("trading_bot.client")

TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIError(Exception):
    """Raised when Binance returns an error response."""

    def __init__(self, status_code: int, error_code: int, message: str):
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        super().__init__(f"Binance API error {error_code}: {message} (HTTP {status_code})")


class BinanceTestnetClient:
    """
    Lightweight wrapper around the Binance Futures Testnet REST API.

    Handles HMAC-SHA256 signing and provides methods for
    placing orders and fetching account/exchange info.
    """

    def __init__(self, api_key: str, api_secret: str, base_url: str = TESTNET_BASE_URL):
        if not api_key or not api_secret:
            raise ValueError(
                "API key and secret are required. "
                "Set BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET env vars."
            )
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

    def _generate_signature(self, params: dict) -> str:
        """Create HMAC-SHA256 signature from query parameters."""
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _get_timestamp(self) -> int:
        """Current time in milliseconds for API requests."""
        return int(time.time() * 1000)

    def _send_signed_request(self, method: str, endpoint: str, params: dict) -> dict:
        """
        Send a signed request to the API.
        Adds timestamp and signature automatically.
        """
        url = f"{self.base_url}{endpoint}"
        params["timestamp"] = self._get_timestamp()
        params["signature"] = self._generate_signature(params)

        logger.debug("Request: %s %s | params: %s", method, endpoint, params)

        try:
            if method == "GET":
                response = self.session.get(url, params=params, timeout=10)
            elif method == "POST":
                response = self.session.post(url, data=params, timeout=10)
            elif method == "DELETE":
                response = self.session.delete(url, params=params, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
        except requests.exceptions.ConnectionError as e:
            logger.error("Network error connecting to %s: %s", url, e)
            raise ConnectionError(f"Failed to connect to Binance API: {e}") from e
        except requests.exceptions.Timeout:
            logger.error("Request timed out: %s %s", method, url)
            raise TimeoutError("Binance API request timed out after 10 seconds")
        except requests.exceptions.RequestException as e:
            logger.error("Request failed: %s", e)
            raise

        logger.debug("Response [%d]: %s", response.status_code, response.text)

        data = response.json()

        # Binance returns {"code": ..., "msg": ...} on errors
        if response.status_code >= 400 or "code" in data:
            error_code = data.get("code", response.status_code)
            error_msg = data.get("msg", "Unknown error")
            logger.error(
                "API error on %s: code=%s msg=%s", endpoint, error_code, error_msg
            )
            raise BinanceAPIError(response.status_code, error_code, error_msg)

        return data

    def place_order(self, **params) -> dict:
        """
        Place an order on Binance Futures Testnet.

        Args:
            symbol: trading pair (e.g. BTCUSDT)
            side: BUY or SELL
            type: MARKET, LIMIT, STOP_MARKET, etc.
            quantity: order size
            price: limit price (optional for MARKET)
            stopPrice: trigger price (for STOP orders)
            timeInForce: GTC, IOC, FOK (required for LIMIT)

        Returns:
            dict with order response from Binance
        """
        return self._send_signed_request("POST", "/fapi/v1/order", params)

    def get_account_info(self) -> dict:
        """Fetch current account information (balances, positions)."""
        return self._send_signed_request("GET", "/fapi/v2/account", {})

    def get_exchange_info(self) -> dict:
        """
        Fetch exchange info (symbols, filters, etc).
        This is a public endpoint — no signature needed.
        """
        url = f"{self.base_url}/fapi/v1/exchangeInfo"
        logger.debug("Request: GET %s", url)

        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            logger.error("Failed to fetch exchange info: %s", e)
            raise

        return response.json()
