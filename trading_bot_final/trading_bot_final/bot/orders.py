import logging
from decimal import Decimal
from typing import Any, Dict, Optional

from .client import BinanceFuturesClient

log = logging.getLogger("trading_bot.orders")
ORDER_ENDPOINT = "/fapi/v1/order"


def _fmt(value: Optional[Decimal]) -> Optional[str]:
    if value is None:
        return None
    return f"{value:f}"


def place_market_order(client: BinanceFuturesClient, symbol: str, side: str, quantity: Decimal) -> Dict[str, Any]:
    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": _fmt(quantity),
    }
    log.info("Placing MARKET order | symbol=%s side=%s qty=%s", symbol, side, quantity)
    response = client.post(ORDER_ENDPOINT, params=params)
    log.info("MARKET order placed | orderId=%s status=%s", response.get("orderId"), response.get("status"))
    return response


def place_limit_order(client: BinanceFuturesClient, symbol: str, side: str, quantity: Decimal, price: Decimal, time_in_force: str = "GTC") -> Dict[str, Any]:
    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": _fmt(quantity),
        "price": _fmt(price),
        "timeInForce": time_in_force,
    }
    log.info("Placing LIMIT order | symbol=%s side=%s qty=%s price=%s", symbol, side, quantity, price)
    response = client.post(ORDER_ENDPOINT, params=params)
    log.info("LIMIT order placed | orderId=%s status=%s", response.get("orderId"), response.get("status"))
    return response


def place_stop_market_order(client: BinanceFuturesClient, symbol: str, side: str, quantity: Decimal, stop_price: Decimal) -> Dict[str, Any]:
    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP_MARKET",
        "quantity": _fmt(quantity),
        "stopPrice": _fmt(stop_price),
    }
    log.info("Placing STOP_MARKET order | symbol=%s side=%s qty=%s stopPrice=%s", symbol, side, quantity, stop_price)
    response = client.post(ORDER_ENDPOINT, params=params)
    log.info("STOP_MARKET order placed | orderId=%s status=%s", response.get("orderId"), response.get("status"))
    return response


def place_stop_limit_order(client: BinanceFuturesClient, symbol: str, side: str, quantity: Decimal, price: Decimal, stop_price: Decimal, time_in_force: str = "GTC") -> Dict[str, Any]:
    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP",
        "quantity": _fmt(quantity),
        "price": _fmt(price),
        "stopPrice": _fmt(stop_price),
        "timeInForce": time_in_force,
    }
    log.info("Placing STOP order | symbol=%s side=%s qty=%s price=%s stopPrice=%s", symbol, side, quantity, price, stop_price)
    response = client.post(ORDER_ENDPOINT, params=params)
    log.info("STOP order placed | orderId=%s status=%s", response.get("orderId"), response.get("status"))
    return response


def format_order_response(response: Dict[str, Any]) -> str:
    lines = [
        "",
        "=" * 52,
        "         ORDER RESPONSE",
        "=" * 52,
        f"  Order ID    : {response.get('orderId', 'N/A')}",
        f"  Symbol      : {response.get('symbol', 'N/A')}",
        f"  Side        : {response.get('side', 'N/A')}",
        f"  Type        : {response.get('type', 'N/A')}",
        f"  Status      : {response.get('status', 'N/A')}",
        f"  Orig Qty    : {response.get('origQty', 'N/A')}",
        f"  Executed Qty: {response.get('executedQty', 'N/A')}",
        f"  Avg Price   : {response.get('avgPrice', 'N/A')}",
        f"  Limit Price : {response.get('price', 'N/A')}",
        f"  Time-in-F.  : {response.get('timeInForce', 'N/A')}",
        f"  Client OId  : {response.get('clientOrderId', 'N/A')}",
        "=" * 52,
    ]
    return "\n".join(lines)
