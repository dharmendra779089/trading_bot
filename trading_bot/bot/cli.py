"""
cli.py — Command-line interface for the Binance Futures Testnet trading bot.

Usage examples
--------------
  # Market buy
  python -m bot.cli --api-key KEY --api-secret SECRET \
      --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit sell
  python -m bot.cli --api-key KEY --api-secret SECRET \
      --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000

  # Stop-Market (bonus order type)
  python -m bot.cli --api-key KEY --api-secret SECRET \
      --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 60000

  # Credentials via environment variables (recommended)
  export BINANCE_API_KEY=your_key
  export BINANCE_API_SECRET=your_secret
  python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
"""

import argparse
import logging
import os
import sys

from .client import BinanceClient, BinanceClientError
from .logging_config import setup_logging
from .orders import (
    format_order_response,
    place_limit_order,
    place_market_order,
    place_stop_market_order,
)
from .validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    creds = parser.add_argument_group("API credentials (or set env vars)")
    creds.add_argument(
        "--api-key",
        default=os.getenv("BINANCE_API_KEY"),
        help="Binance API key (default: $BINANCE_API_KEY)",
    )
    creds.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_API_SECRET"),
        help="Binance API secret (default: $BINANCE_API_SECRET)",
    )

    order = parser.add_argument_group("Order parameters")
    order.add_argument("--symbol",     required=True, help="Trading pair, e.g. BTCUSDT")
    order.add_argument("--side",       required=True, help="BUY or SELL")
    order.add_argument("--type",       required=True, dest="order_type",
                       help="MARKET, LIMIT, or STOP_MARKET")
    order.add_argument("--quantity",   required=True, help="Order quantity")
    order.add_argument("--price",      default=None,
                       help="Limit price (required for LIMIT orders)")
    order.add_argument("--stop-price", default=None, dest="stop_price",
                       help="Stop price (required for STOP_MARKET orders)")
    order.add_argument("--tif",        default="GTC",
                       help="Time-in-force for LIMIT orders (default: GTC)")

    parser.add_argument("--log-dir", default="logs", help="Directory for log files")
    return parser


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    # Logging — set up before anything else so every step is captured
    log_path = setup_logging(log_dir=args.log_dir)
    print(f"\n📄 Logging to: {log_path}\n")

    logger.info("=== Trading Bot started ===")
    logger.debug("Raw CLI args: %s", vars(args))

    # ── Credentials ──────────────────────────────────────────────────────────
    if not args.api_key or not args.api_secret:
        logger.error("API credentials missing. Provide --api-key / --api-secret or set env vars.")
        print("\n❌ ERROR: API key and secret are required.\n"
              "   Set --api-key / --api-secret or export BINANCE_API_KEY / BINANCE_API_SECRET.\n")
        return 1

    # ── Validate inputs ───────────────────────────────────────────────────────
    try:
        symbol     = validate_symbol(args.symbol)
        side       = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity   = validate_quantity(args.quantity)

        price      = validate_price(args.price)       if args.price      else None
        stop_price = validate_stop_price(args.stop_price) if args.stop_price else None

        # Cross-field checks
        if order_type == "LIMIT" and price is None:
            raise ValueError("--price is required for LIMIT orders.")
        if order_type == "STOP_MARKET" and stop_price is None:
            raise ValueError("--stop-price is required for STOP_MARKET orders.")

    except ValueError as exc:
        logger.error("Validation error: %s", exc)
        print(f"\n❌ Validation error: {exc}\n")
        return 1

    # ── Print order request summary ──────────────────────────────────────────
    print("─" * 50)
    print("  ORDER REQUEST SUMMARY")
    print("─" * 50)
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {quantity}")
    if price:
        print(f"  Price      : {price}")
    if stop_price:
        print(f"  Stop Price : {stop_price}")
    print("─" * 50)
    print()

    logger.info(
        "Order request — symbol=%s side=%s type=%s qty=%s price=%s stop=%s",
        symbol, side, order_type, quantity, price, stop_price,
    )

    # ── Place order ──────────────────────────────────────────────────────────
    client = BinanceClient(api_key=args.api_key, api_secret=args.api_secret)

    try:
        if order_type == "MARKET":
            response = place_market_order(client, symbol, side, quantity)
        elif order_type == "LIMIT":
            response = place_limit_order(client, symbol, side, quantity, price, args.tif)
        else:  # STOP_MARKET
            response = place_stop_market_order(client, symbol, side, quantity, stop_price)

    except BinanceClientError as exc:
        logger.error("Binance API error: code=%s msg=%s", exc.code, exc.message)
        print(f"\n❌ Binance API error [{exc.code}]: {exc.message}\n")
        return 1
    except Exception as exc:
        logger.exception("Unexpected error while placing order")
        print(f"\n❌ Unexpected error: {exc}\n")
        return 1

    # ── Print response ───────────────────────────────────────────────────────
    print(format_order_response(response))
    status = response.get("status", "UNKNOWN")
    if status in ("FILLED", "NEW", "PARTIALLY_FILLED"):
        print(f"\n✅ Order placed successfully! Status: {status}\n")
        logger.info("Order placed successfully. orderId=%s status=%s", response.get("orderId"), status)
    else:
        print(f"\n⚠️  Order submitted but status is: {status}\n")
        logger.warning("Unexpected order status: %s", status)

    logger.info("=== Trading Bot finished ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
