import argparse
import logging
import os
import sys

from .client import BinanceFuturesClient, BinanceClientError
from .logging_config import setup_logging
from .orders import (
    place_market_order,
    place_limit_order,
    place_stop_market_order,
    place_stop_limit_order,
    format_order_response,
)
from .validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
)

setup_logging()
log = logging.getLogger("trading_bot.cli")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet – Order Placement CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
EXAMPLES:
  Market BUY:
    python -m bot.cli --api-key KEY --api-secret SECRET --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  Limit SELL:
    python -m bot.cli --api-key KEY --api-secret SECRET --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000

  Stop-Market SELL:
    python -m bot.cli --api-key KEY --api-secret SECRET --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 58000
        """,
    )

    parser.add_argument("--api-key",     default=os.getenv("BINANCE_API_KEY", ""),    help="Binance Testnet API Key")
    parser.add_argument("--api-secret",  default=os.getenv("BINANCE_API_SECRET", ""), help="Binance Testnet API Secret")
    parser.add_argument("--symbol",      required=True, help="e.g. BTCUSDT")
    parser.add_argument("--side",        required=True, choices=["BUY", "SELL"])
    parser.add_argument("--type",        required=True, dest="order_type", choices=["MARKET", "LIMIT", "STOP_MARKET", "STOP"])
    parser.add_argument("--quantity",    required=True, help="Quantity of base asset")
    parser.add_argument("--price",       default=None,  help="Limit price (required for LIMIT/STOP)")
    parser.add_argument("--stop-price",  default=None,  dest="stop_price", help="Stop trigger price (required for STOP_MARKET/STOP)")
    parser.add_argument("--tif",         default="GTC", choices=["GTC", "IOC", "FOK"], help="Time-in-force (default: GTC)")
    parser.add_argument("--base-url",    default="https://testnet.binancefuture.com", help="API base URL")
    parser.add_argument("--log-level",   default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"])

    return parser


def print_summary(symbol, side, order_type, quantity, price=None, stop_price=None):
    print()
    print("=" * 52)
    print("         ORDER REQUEST SUMMARY")
    print("=" * 52)
    print(f"  Symbol      : {symbol}")
    print(f"  Side        : {side}")
    print(f"  Order Type  : {order_type}")
    print(f"  Quantity    : {quantity}")
    if price:
        print(f"  Price       : {price}")
    if stop_price:
        print(f"  Stop Price  : {stop_price}")
    print("=" * 52)
    print()


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    # Validate credentials
    if not args.api_key or not args.api_secret:
        print()
        print("ERROR: API Key and Secret are required!")
        print()
        print("Pass them like this:")
        print('  python -m bot.cli --api-key "YOUR_KEY" --api-secret "YOUR_SECRET" ...')
        print()
        print("Get your keys from: https://testnet.binancefuture.com")
        print("  1. Login with GitHub")
        print("  2. Click 'API Key' at the top")
        print("  3. Click 'Generate'")
        print()
        sys.exit(1)

    # Validate inputs
    try:
        symbol     = validate_symbol(args.symbol)
        side       = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity   = validate_quantity(args.quantity)
        price      = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValueError as exc:
        log.error("Validation error: %s", exc)
        print(f"\nERROR: {exc}\n")
        sys.exit(1)

    # Print request summary
    print_summary(symbol, side, order_type, quantity, price, stop_price)

    # Create client
    client = BinanceFuturesClient(
        api_key=args.api_key,
        api_secret=args.api_secret,
        base_url=args.base_url,
    )

    # Ping check
    if not client.ping():
        print("\nERROR: Cannot reach Binance Futures Testnet. Check your internet connection.\n")
        sys.exit(1)

    # Place order
    try:
        if order_type == "MARKET":
            response = place_market_order(client, symbol, side, quantity)
        elif order_type == "LIMIT":
            response = place_limit_order(client, symbol, side, quantity, price, args.tif)
        elif order_type == "STOP_MARKET":
            response = place_stop_market_order(client, symbol, side, quantity, stop_price)
        elif order_type == "STOP":
            response = place_stop_limit_order(client, symbol, side, quantity, price, stop_price, args.tif)

    except BinanceClientError as exc:
        log.error("Order failed | code=%s msg=%s", exc.code, exc.message)
        print(f"\nOrder FAILED → [{exc.code}] {exc.message}\n")
        sys.exit(1)
    except Exception as exc:
        log.exception("Unexpected error: %s", exc)
        print(f"\nUnexpected error: {exc}\n")
        sys.exit(1)

    # Print response
    print(format_order_response(response))
    print("\n  Order placed SUCCESSFULLY!\n")
    log.info("Order completed successfully | orderId=%s", response.get("orderId"))


if __name__ == "__main__":
    main()
