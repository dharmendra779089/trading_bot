"""
orders.py — Order construction and placement logic.
Builds the correct parameter set for each order type and calls the client.
"""

import logging
from decimal import Decimal

from .client import BinanceClient

logger = logging.getLogger(__name__)


def _format_decimal(d: Decimal) -> str:
    """Return a compact decimal string without trailing zeros."""
    return format(d.normalize(), "f")


def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: Decimal,
) -> dict:
    params = dict(
        symbol=symbol,
        side=side,
        type="MARKET",
        quantity=_format_decimal(quantity),
    )
    logger.info("Placing MARKET order: %s", params)
    response = client.place_order(**params)
    logger.info("MARKET order response: %s", response)
    return response


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: Decimal,
    price: Decimal,
    time_in_force: str = "GTC",
) -> dict:
    params = dict(
        symbol=symbol,
        side=side,
        type="LIMIT",
        quantity=_format_decimal(quantity),
        price=_format_decimal(price),
        timeInForce=time_in_force,
    )
    logger.info("Placing LIMIT order: %s", params)
    response = client.place_order(**params)
    logger.info("LIMIT order response: %s", response)
    return response


def place_stop_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: Decimal,
    stop_price: Decimal,
) -> dict:
    """Bonus: Stop-Market order (closes/opens at market once stop price is hit)."""
    params = dict(
        symbol=symbol,
        side=side,
        type="STOP_MARKET",
        quantity=_format_decimal(quantity),
        stopPrice=_format_decimal(stop_price),
    )
    logger.info("Placing STOP_MARKET order: %s", params)
    response = client.place_order(**params)
    logger.info("STOP_MARKET order response: %s", response)
    return response


def format_order_response(response: dict) -> str:
    """Return a tidy multi-line summary of an order response."""
    lines = [
        "─" * 50,
        "  ORDER RESPONSE",
        "─" * 50,
        f"  Order ID      : {response.get('orderId', 'N/A')}",
        f"  Symbol        : {response.get('symbol', 'N/A')}",
        f"  Side          : {response.get('side', 'N/A')}",
        f"  Type          : {response.get('type', 'N/A')}",
        f"  Status        : {response.get('status', 'N/A')}",
        f"  Orig Qty      : {response.get('origQty', 'N/A')}",
        f"  Executed Qty  : {response.get('executedQty', 'N/A')}",
        f"  Avg Price     : {response.get('avgPrice', 'N/A')}",
        f"  Price         : {response.get('price', 'N/A')}",
        f"  Stop Price    : {response.get('stopPrice', 'N/A')}",
        f"  Time in Force : {response.get('timeInForce', 'N/A')}",
        f"  Client OID    : {response.get('clientOrderId', 'N/A')}",
        "─" * 50,
    ]
    return "\n".join(lines)
