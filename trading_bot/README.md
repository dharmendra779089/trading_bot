# Binance Futures Testnet Trading Bot

A clean Python CLI application to place **Market**, **Limit**, and **Stop-Market** orders on the [Binance Futures Testnet](https://testnet.binancefuture.com) (USDT-M).

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST client (signing, HTTP, error mapping)
│   ├── orders.py          # Order placement logic per type
│   ├── validators.py      # CLI input validation
│   ├── logging_config.py  # Dual-output logging (console + file)
│   └── cli.py             # argparse CLI entry point
├── logs/
│   ├── market_order_sample.log
│   └── limit_order_sample.log
├── README.md
└── requirements.txt
```

---

## Setup

### 1. Get Testnet Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account
3. Click **API Key** → copy your **API Key** and **Secret Key**

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

> Requires Python 3.10+. No third-party Binance SDK needed — only `requests`.

### 3. Set Credentials (recommended)

```bash
export BINANCE_API_KEY=your_api_key_here
export BINANCE_API_SECRET=your_api_secret_here
```

Or pass them directly with `--api-key` / `--api-secret` flags.

---

## Running the Bot

Run from the `trading_bot/` directory:

```bash
cd trading_bot
```

### Place a MARKET BUY order

```bash
python -m bot.cli \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

### Place a LIMIT SELL order

```bash
python -m bot.cli \
  --symbol BTCUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.001 \
  --price 70000
```

### Place a STOP_MARKET order (bonus)

```bash
python -m bot.cli \
  --symbol BTCUSDT \
  --side SELL \
  --type STOP_MARKET \
  --quantity 0.001 \
  --stop-price 60000
```

### Pass credentials inline (alternative)

```bash
python -m bot.cli \
  --api-key YOUR_KEY \
  --api-secret YOUR_SECRET \
  --symbol ETHUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.01
```

---

## CLI Reference

| Flag | Required | Description |
|---|---|---|
| `--symbol` | ✅ | Trading pair (e.g. `BTCUSDT`) |
| `--side` | ✅ | `BUY` or `SELL` |
| `--type` | ✅ | `MARKET`, `LIMIT`, or `STOP_MARKET` |
| `--quantity` | ✅ | Order size |
| `--price` | LIMIT only | Limit price |
| `--stop-price` | STOP_MARKET only | Trigger price |
| `--tif` | ❌ | Time-in-force for LIMIT orders (default: `GTC`) |
| `--api-key` | ❌* | Binance API key |
| `--api-secret` | ❌* | Binance API secret |
| `--log-dir` | ❌ | Log output directory (default: `logs/`) |

*\*Required if env vars are not set.*

---

## Sample Output

```
📄 Logging to: logs/trading_bot_20250115_102341.log

──────────────────────────────────────────────────
  ORDER REQUEST SUMMARY
──────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
──────────────────────────────────────────────────

──────────────────────────────────────────────────
  ORDER RESPONSE
──────────────────────────────────────────────────
  Order ID      : 3784521
  Symbol        : BTCUSDT
  Side          : BUY
  Type          : MARKET
  Status        : FILLED
  Orig Qty      : 0.001
  Executed Qty  : 0.001
  Avg Price     : 42318.50000
  ...
──────────────────────────────────────────────────

✅ Order placed successfully! Status: FILLED
```

---

## Logging

Each run creates a timestamped log file in the `logs/` directory:
- **Console** → INFO level (clean output)
- **File** → DEBUG level (full request/response detail)

Sample logs for a MARKET and LIMIT order are included in the `logs/` folder.

---

## Assumptions

- **Testnet only** — the base URL is hardcoded to `https://testnet.binancefuture.com`.
- Quantities and prices are validated client-side before any API call is made.
- `STOP_MARKET` is implemented as the bonus third order type.
- No external Binance SDK is used — all API calls are raw HMAC-SHA256 signed REST requests via `requests`.
