"""
Input Validation Module

PURPOSE: Validates all user input before sending orders to Binance API.
         Prevents invalid orders that would be rejected by the exchange.

WHAT THIS MODULE DOES:
- Validates trading symbols (e.g., BTCUSDT format)
- Validates order sides (BUY/SELL)
- Validates order types (MARKET/LIMIT/STOP_LIMIT)
- Validates quantities and prices are positive numbers
- Ensures LIMIT orders have a price specified
"""

import re
from typing import Optional
from decimal import Decimal, InvalidOperation


class ValidationError(Exception):
    """
    Custom exception for validation failures.
    
    PURPOSE: Makes it easy to catch and handle validation errors separately
             from other types of errors (like network issues).
    
    Example:
        raise ValidationError("Quantity must be positive")
    """
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validates and formats a trading symbol.
    
    PURPOSE: Ensures the symbol matches Binance's format requirements.
             Binance symbols must be uppercase and follow specific patterns.
    
    HOW IT WORKS:
    1. Checks symbol is not empty
    2. Converts to uppercase (user might type 'btcusdt')
    3. Validates format using regex pattern
    4. Returns cleaned symbol
    
    Args:
        symbol (str): Trading pair symbol (e.g., 'BTCUSDT', 'ethusdt')
    
    Returns:
        str: Validated and uppercase symbol
    
    Raises:
        ValidationError: If symbol is invalid
    
    Valid Examples:
        'BTCUSDT' -> 'BTCUSDT'
        'btcusdt' -> 'BTCUSDT'
        'ETH-USDT' -> ValidationError (no dashes allowed)
    """
    if not symbol:
        raise ValidationError("Symbol cannot be empty")
    
    # Convert to uppercase for consistency
    symbol = symbol.upper().strip()
    
    # Binance symbols are typically: BASE + QUOTE (e.g., BTC + USDT)
    # Must be 6-20 characters, letters only
    # Pattern: ^[A-Z]{2,10}USDT?$ or similar
    symbol_pattern = r'^[A-Z]{2,20}$'
    
    if not re.match(symbol_pattern, symbol):
        raise ValidationError(
            f"Invalid symbol format: '{symbol}'. "
            "Symbol must contain only uppercase letters (e.g., BTCUSDT, ETHUSDT)"
        )
    
    # Most futures contracts end with USDT
    # Warn if it doesn't (might be a mistake)
    if not symbol.endswith('USDT'):
        # This is just a warning, not an error - some symbols might be valid
        pass
    
    return symbol


def validate_side(side: str) -> str:
    """
    Validates order side (direction).
    
    PURPOSE: Ensures user specified a valid trading direction.
             Binance only accepts 'BUY' or 'SELL'.
    
    HOW IT WORKS:
    1. Converts to uppercase
    2. Checks against allowed values
    3. Returns validated side
    
    Args:
        side (str): Order side ('BUY' or 'SELL')
    
    Returns:
        str: Validated uppercase side
    
    Raises:
        ValidationError: If side is not BUY or SELL
    
    Examples:
        'buy' -> 'BUY'
        'SELL' -> 'SELL'
        'long' -> ValidationError
    """
    if not side:
        raise ValidationError("Side cannot be empty")
    
    side = side.upper().strip()
    
    # Binance only accepts these two values for futures
    valid_sides = ['BUY', 'SELL']
    
    if side not in valid_sides:
        raise ValidationError(
            f"Invalid side: '{side}'. Must be one of: {', '.join(valid_sides)}"
        )
    
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validates order type.
    
    PURPOSE: Ensures the order type is supported by this bot and Binance.
    
    HOW IT WORKS:
    1. Converts to uppercase
    2. Checks against supported types
    3. Returns validated type
    
    Args:
        order_type (str): Type of order (e.g., 'MARKET', 'LIMIT')
    
    Returns:
        str: Validated uppercase order type
    
    Raises:
        ValidationError: If order type is not supported
    
    Supported Types:
        - MARKET: Execute immediately at current price
        - LIMIT: Execute only at specified price or better
        - STOP_LIMIT: (Bonus feature) Trigger limit order at stop price
    """
    if not order_type:
        raise ValidationError("Order type cannot be empty")
    
    order_type = order_type.upper().strip()
    
    # Types supported by this bot
    # We include STOP_LIMIT as a bonus feature
    valid_types = ['MARKET', 'LIMIT', 'STOP_LIMIT']
    
    if order_type not in valid_types:
        raise ValidationError(
            f"Invalid order type: '{order_type}'. "
            f"Supported types: {', '.join(valid_types)}"
        )
    
    return order_type


def validate_quantity(quantity: str) -> float:
    """
    Validates and converts quantity to float.
    
    PURPOSE: Ensures quantity is a valid positive number.
             Prevents placing orders for 0 or negative amounts.
    
    HOW IT WORKS:
    1. Attempts to convert string to Decimal (more precise than float)
    2. Checks if positive
    3. Converts to float for API (Binance accepts float)
    4. Returns validated quantity
    
    Args:
        quantity (str): Quantity to trade (e.g., '0.001', '1.5')
    
    Returns:
        float: Validated positive quantity
    
    Raises:
        ValidationError: If quantity is invalid or non-positive
    
    Examples:
        '0.001' -> 0.001
        '10' -> 10.0
        '-5' -> ValidationError (negative)
        'abc' -> ValidationError (not a number)
    """
    if not quantity:
        raise ValidationError("Quantity cannot be empty")
    
    try:
        # Use Decimal for precise number handling
        # Avoids floating point precision issues
        qty = Decimal(str(quantity).strip())
    except (InvalidOperation, ValueError):
        raise ValidationError(
            f"Invalid quantity: '{quantity}'. Must be a valid number (e.g., 0.001, 1.5)"
        )
    
    # Quantity must be positive
    if qty <= 0:
        raise ValidationError(
            f"Quantity must be positive. Got: {quantity}"
        )
    
    # Convert to float for API
    return float(qty)


def validate_price(price: Optional[str], order_type: str) -> Optional[float]:
    """
    Validates price parameter.
    
    PURPOSE: Ensures price is provided for LIMIT orders and is valid.
             MARKET orders don't need a price.
    
    HOW IT WORKS:
    1. If MARKET order, price should be None (returns None)
    2. If LIMIT/STOP_LIMIT order, price is required
    3. Validates price is positive number
    4. Returns validated price
    
    Args:
        price (Optional[str]): Price to execute at (required for LIMIT/STOP_LIMIT)
        order_type (str): Type of order being placed
    
    Returns:
        Optional[float]: Validated price or None for MARKET orders
    
    Raises:
        ValidationError: If price is invalid or missing for LIMIT orders
    
    Examples:
        (None, 'MARKET') -> None (OK)
        ('45000', 'LIMIT') -> 45000.0
        (None, 'LIMIT') -> ValidationError (price required)
        ('-100', 'LIMIT') -> ValidationError (negative price)
    """
    # MARKET orders execute at current market price
    # They don't need a price parameter
    if order_type == 'MARKET':
        if price is not None:
            # Warning: User provided price for MARKET order (will be ignored)
            pass
        return None
    
    # LIMIT and STOP_LIMIT orders REQUIRE a price
    if order_type in ['LIMIT', 'STOP_LIMIT']:
        if not price:
            raise ValidationError(
                f"{order_type} orders require a price. "
                "Example: --price 45000"
            )
        
        try:
            # Convert and validate price
            price_decimal = Decimal(str(price).strip())
        except (InvalidOperation, ValueError):
            raise ValidationError(
                f"Invalid price: '{price}'. Must be a valid number (e.g., 45000, 0.5)"
            )
        
        # Price must be positive
        if price_decimal <= 0:
            raise ValidationError(
                f"Price must be positive. Got: {price}"
            )
        
        return float(price_decimal)
    
    return None


def validate_stop_price(stop_price: Optional[str], order_type: str) -> Optional[float]:
    """
    Validates stop price for STOP_LIMIT orders.
    
    PURPOSE: STOP_LIMIT orders need a stop price (trigger price).
             This is the price at which the limit order is activated.
    
    HOW IT WORKS:
    1. Only required for STOP_LIMIT orders
    2. Must be a positive number
    3. Returns validated stop price
    
    Args:
        stop_price (Optional[str]): Price that triggers the limit order
        order_type (str): Type of order being placed
    
    Returns:
        Optional[float]: Validated stop price or None
    
    Raises:
        ValidationError: If stop price is missing or invalid for STOP_LIMIT
    
    Example:
        ('46000', 'STOP_LIMIT') -> 46000.0
        (None, 'STOP_LIMIT') -> ValidationError
        (None, 'MARKET') -> None (OK)
    """
    if order_type != 'STOP_LIMIT':
        return None
    
    if not stop_price:
        raise ValidationError(
            "STOP_LIMIT orders require a stop price. "
            "Example: --stop-price 46000"
        )
    
    try:
        stop_price_decimal = Decimal(str(stop_price).strip())
    except (InvalidOperation, ValueError):
        raise ValidationError(
            f"Invalid stop price: '{stop_price}'. Must be a valid number"
        )
    
    if stop_price_decimal <= 0:
        raise ValidationError(
            f"Stop price must be positive. Got: {stop_price}"
        )
    
    return float(stop_price_decimal)


def validate_all_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None
) -> dict:
    """
    Validates all order parameters at once.
    
    PURPOSE: Main validation function that checks everything together.
             Returns a clean dictionary ready to send to the API.
    
    HOW IT WORKS:
    1. Validates each parameter using specific validators
    2. Collects all validated values
    3. Returns structured dictionary
    
    Args:
        symbol: Trading pair (e.g., 'BTCUSDT')
        side: Order direction ('BUY' or 'SELL')
        order_type: Order type ('MARKET', 'LIMIT', 'STOP_LIMIT')
        quantity: Amount to trade
        price: Execution price (for LIMIT orders)
        stop_price: Trigger price (for STOP_LIMIT orders)
    
    Returns:
        dict: Validated parameters ready for API
    
    Raises:
        ValidationError: If any validation fails
    
    Example:
        validated = validate_all_inputs('BTCUSDT', 'BUY', 'LIMIT', '0.001', '45000')
        # Returns: {
        #     'symbol': 'BTCUSDT',
        #     'side': 'BUY',
        #     'order_type': 'LIMIT',
        #     'quantity': 0.001,
        #     'price': 45000.0
        # }
    """
    return {
        'symbol': validate_symbol(symbol),
        'side': validate_side(side),
        'order_type': validate_order_type(order_type),
        'quantity': validate_quantity(quantity),
        'price': validate_price(price, order_type.upper()),
        'stop_price': validate_stop_price(stop_price, order_type.upper())
    }