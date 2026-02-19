"""Order placement logic for Binance Futures."""

import logging
from typing import Optional
from binance.client import Client
from binance.exceptions import BinanceAPIException

logger = logging.getLogger(__name__)


class OrderError(Exception):
    """Custom exception for order placement errors."""
    pass


def _safe_float(val):
    try:
        return float(val)
    except Exception:
        return None


def get_available_usdt_balance(client: Client) -> Optional[float]:
    """
    Best-effort read of available USDT balance for USDT-margined futures.

    Returns:
        Available balance as float, or None if unavailable.
    """
    try:
        info = client.futures_account()
    except Exception:
        return None

    if isinstance(info, dict):
        # Some responses include a top-level availableBalance
        if "availableBalance" in info:
            return _safe_float(info.get("availableBalance"))

        # Others provide assets list with per-asset balances
        assets = info.get("assets")
        if isinstance(assets, list):
            for a in assets:
                if isinstance(a, dict) and (a.get("asset") == "USDT"):
                    return _safe_float(a.get("availableBalance") or a.get("walletBalance"))

    return None


def estimate_order_notional_usdt(
    client: Client,
    symbol: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
) -> Optional[float]:
    """
    Estimate USDT notional for a USDT-margined futures order.

    For LIMIT orders uses the provided price. For MARKET orders uses mark price.
    """
    px = None
    if order_type == "LIMIT":
        px = price
    else:
        try:
            mp = client.futures_mark_price(symbol=symbol)
            if isinstance(mp, dict):
                px = _safe_float(mp.get("markPrice") or mp.get("price"))
        except Exception:
            px = None

    if px is None:
        return None
    return float(quantity) * float(px)


def place_order(
    client: Client,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float = None,
    check_balance: bool = True,
) -> dict:
    """
    Place an order on Binance Futures Testnet.
    
    Args:
        client: Binance client instance
        symbol: Trading symbol (e.g., BTCUSDT)
        side: Order side (BUY/SELL)
        order_type: Order type (MARKET/LIMIT)
        quantity: Order quantity
        price: Order price (required for LIMIT orders)
        
    Returns:
        Order response dictionary
        
    Raises:
        OrderError: If order placement fails
    """
    try:
        if check_balance:
            available = get_available_usdt_balance(client)
            est_notional = estimate_order_notional_usdt(
                client=client,
                symbol=symbol,
                order_type=order_type,
                quantity=quantity,
                price=price,
            )
            if available is not None and est_notional is not None and est_notional > available:
                raise OrderError(
                    f"Insufficient available USDT balance. "
                    f"Available: {available:.8f}, estimated order notional: {est_notional:.8f}"
                )

        # Prepare order parameters
        order_params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity
        }
        
        # Add price for LIMIT orders
        if order_type == "LIMIT":
            if price is None:
                raise OrderError("Price is required for LIMIT orders")
            order_params["timeInForce"] = "GTC"  # Good Till Cancel
            order_params["price"] = price
        
        logger.info(f"Placing {order_type} {side} order: {order_params}")
        
        # Place order using Binance Futures API
        response = client.futures_create_order(**order_params)
        
        logger.info(f"Order placed successfully: {response}")
        
        return response
        
    except BinanceAPIException as e:
        error_msg = f"Binance API error: {e.status_code} - {e.message}"
        logger.error(error_msg)
        raise OrderError(error_msg)
    except Exception as e:
        error_msg = f"Failed to place order: {str(e)}"
        logger.error(error_msg)
        raise OrderError(error_msg)


def format_order_response(response: dict) -> str:
    """
    Format order response for display.
    
    Args:
        response: Order response from Binance API
        
    Returns:
        Formatted string representation
    """
    lines = [
        "\n" + "=" * 50,
        "ORDER RESPONSE",
        "=" * 50,
        f"Order ID: {response.get('orderId', 'N/A')}",
        f"Symbol: {response.get('symbol', 'N/A')}",
        f"Side: {response.get('side', 'N/A')}",
        f"Type: {response.get('type', 'N/A')}",
        f"Status: {response.get('status', 'N/A')}",
        f"Quantity: {response.get('origQty', 'N/A')}",
    ]
    
    # Add executed quantity if available
    if 'executedQty' in response:
        lines.append(f"Executed Quantity: {response.get('executedQty', '0')}")
    
    # Add average price if available
    if 'avgPrice' in response and response['avgPrice']:
        lines.append(f"Average Price: {response.get('avgPrice', 'N/A')}")
    elif 'price' in response:
        lines.append(f"Price: {response.get('price', 'N/A')}")
    
    # Add time if available
    if 'updateTime' in response:
        lines.append(f"Update Time: {response.get('updateTime', 'N/A')}")
    
    lines.append("=" * 50 + "\n")
    
    return "\n".join(lines)
