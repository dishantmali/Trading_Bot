"""Input validation for trading bot."""

import logging

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate trading symbol.
    
    Args:
        symbol: Trading symbol (e.g., BTCUSDT)
        
    Returns:
        Validated symbol (uppercase)
        
    Raises:
        ValidationError: If symbol is invalid
    """
    if not symbol or not symbol.strip():
        raise ValidationError("Symbol cannot be empty")
    
    symbol = symbol.strip().upper()
    
    if len(symbol) < 4:
        raise ValidationError("Symbol must be at least 4 characters")
    
    logger.debug(f"Validated symbol: {symbol}")
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side (BUY/SELL).
    
    Args:
        side: Order side
        
    Returns:
        Validated side (uppercase)
        
    Raises:
        ValidationError: If side is invalid
    """
    if not side:
        raise ValidationError("Side cannot be empty")
    
    side = side.strip().upper()
    
    if side not in ["BUY", "SELL"]:
        raise ValidationError(f"Side must be BUY or SELL, got: {side}")
    
    logger.debug(f"Validated side: {side}")
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type (MARKET/LIMIT).
    
    Args:
        order_type: Order type
        
    Returns:
        Validated order type (uppercase)
        
    Raises:
        ValidationError: If order type is invalid
    """
    if not order_type:
        raise ValidationError("Order type cannot be empty")
    
    order_type = order_type.strip().upper()
    
    if order_type not in ["MARKET", "LIMIT"]:
        raise ValidationError(f"Order type must be MARKET or LIMIT, got: {order_type}")
    
    logger.debug(f"Validated order type: {order_type}")
    return order_type


def validate_quantity(quantity: str) -> float:
    """
    Validate order quantity.
    
    Args:
        quantity: Order quantity as string
        
    Returns:
        Validated quantity as float
        
    Raises:
        ValidationError: If quantity is invalid
    """
    if not quantity:
        raise ValidationError("Quantity cannot be empty")
    
    try:
        qty = float(quantity)
    except ValueError:
        raise ValidationError(f"Quantity must be a valid number, got: {quantity}")
    
    if qty <= 0:
        raise ValidationError(f"Quantity must be greater than 0, got: {qty}")
    
    logger.debug(f"Validated quantity: {qty}")
    return qty


def validate_price(price: str, order_type: str) -> float:
    """
    Validate order price (required for LIMIT orders).
    
    Args:
        price: Order price as string
        order_type: Order type (MARKET/LIMIT)
        
    Returns:
        Validated price as float
        
    Raises:
        ValidationError: If price is invalid or missing for LIMIT orders
    """
    order_type = order_type.strip().upper()
    
    if order_type == "LIMIT":
        if not price:
            raise ValidationError("Price is required for LIMIT orders")
        
        try:
            price_val = float(price)
        except ValueError:
            raise ValidationError(f"Price must be a valid number, got: {price}")
        
        if price_val <= 0:
            raise ValidationError(f"Price must be greater than 0, got: {price_val}")
        
        logger.debug(f"Validated price: {price_val}")
        return price_val
    
    # Price not required for MARKET orders
    return None


def validate_order_inputs(symbol: str, side: str, order_type: str, quantity: str, price: str = None) -> dict:
    """
    Validate all order inputs.
    
    Args:
        symbol: Trading symbol
        side: Order side (BUY/SELL)
        order_type: Order type (MARKET/LIMIT)
        quantity: Order quantity
        price: Order price (required for LIMIT)
        
    Returns:
        Dictionary with validated inputs
        
    Raises:
        ValidationError: If any input is invalid
    """
    validated = {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, order_type)
    }
    
    logger.info(f"All inputs validated successfully: {validated}")
    return validated
