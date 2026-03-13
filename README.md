# Binance Futures Testnet Trading Bot

A command-line trading bot that places orders on Binance Futures Testnet (USDT-M). Supports Market, Limit, and Stop-Limit order types with input validation, structured logging, and clean error handling.

## Prerequisites

- Python 3.8 or higher
- Binance Futures Testnet account ([register here](https://testnet.binancefuture.com))
- Testnet API key and secret

## Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/binance-futures-trading-bot.git
   cd binance-futures-trading-bot
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set your API credentials**

   Get your testnet API key and secret from [Binance Futures Testnet](https://testnet.binancefuture.com).

   ```bash
   # Windows (PowerShell)
   $env:BINANCE_TESTNET_API_KEY = "your_api_key_here"
   $env:BINANCE_TESTNET_API_SECRET = "your_api_secret_here"

   # macOS/Linux
   export BINANCE_TESTNET_API_KEY="your_api_key_here"
   export BINANCE_TESTNET_API_SECRET="your_api_secret_here"
   ```

## Usage

### Place a Market Order

Market orders execute instantly at the best available price.

```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a Limit Order

Limit orders sit on the order book until the specified price is reached.

```bash
python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.5 --price 4000
```

### Place a Stop-Limit Order

Stop-limit orders trigger a limit order when the stop price is reached. Useful for stop-losses.

```bash
python cli.py order --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 99000 --stop-price 99500
```

### Additional Options

```bash
# Specify time-in-force (default: GTC)
python cli.py order --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000 --tif IOC

# Show help
python cli.py --help
python cli.py order --help
```

## Example Output

```
==================================================
  ORDER REQUEST SUMMARY
==================================================
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Quantity    : 0.001
--------------------------------------------------

==================================================
  ORDER RESPONSE
==================================================
  Order ID    : 123456789
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Status      : FILLED
  Quantity    : 0.001
  Executed    : 0.001
  Avg Price   : 83421.50
--------------------------------------------------

  >> Order placed successfully!
```

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package init
│   ├── client.py            # Binance API client (signing, HTTP requests)
│   ├── orders.py            # Order placement logic
│   ├── validators.py        # Input validation
│   └── logging_config.py    # Logging setup (file + console)
├── cli.py                   # CLI entry point
├── logs/                    # Log files (auto-generated)
│   └── trading_bot.log
├── requirements.txt
└── README.md
```

## Architecture

The code is split into distinct layers:

- **Client layer** (`bot/client.py`) — handles all HTTP communication with Binance, including request signing (HMAC-SHA256), timestamp generation, and response parsing. Raises `BinanceAPIError` for API-level errors.

- **Order layer** (`bot/orders.py`) — contains the business logic for each order type. Takes validated parameters, calls the client, and returns clean result dicts.

- **Validation layer** (`bot/validators.py`) — validates and normalises user inputs before they reach the API. Catches bad symbols, invalid sides, missing prices, etc.

- **CLI layer** (`cli.py`) — ties everything together. Parses arguments, runs validation, creates the client, places the order, and prints formatted output.

## Logging

All API interactions are logged to `logs/trading_bot.log` with timestamps at DEBUG level. The console shows INFO-level messages to keep terminal output clean.

Log format:
```
2025-03-13 17:45:00 | DEBUG    | trading_bot.client._send_signed_request:78 | Request: POST /fapi/v1/order | params: {...}
2025-03-13 17:45:01 | DEBUG    | trading_bot.client._send_signed_request:94 | Response [200]: {...}
2025-03-13 17:45:01 | INFO     | trading_bot.orders.place_market_order:52  | MARKET order placed — orderId=123 status=FILLED executedQty=0.001
```

## Error Handling

The bot handles several categories of errors:

| Error Type | What Happens |
|---|---|
| Invalid input (bad symbol, negative quantity) | Validation catches it before API call, prints clear message |
| Missing API credentials | Tells you which env vars to set |
| Binance API error (insufficient balance, etc.) | Shows the Binance error code and message |
| Network failure | Catches connection errors and timeouts |
| Unexpected errors | Logs full traceback, shows a summary |

Exit codes:
- `0` — success
- `1` — validation/input error
- `2` — API/network error

## Assumptions

- API credentials are passed via environment variables (not stored in files) for security
- The bot targets Binance Futures Testnet specifically — not the production API
- Quantities and prices should match Binance's minimum order rules for the chosen symbol
- Time-in-force defaults to GTC (Good Til Cancelled) for limit orders
- The `STOP` order type on Binance Futures Testnet is used for stop-limit functionality

## Dependencies

- **requests** — for HTTP communication (no heavy SDK needed)
- Python standard library only beyond that (argparse, logging, hmac, hashlib, etc.)
