"""
Order Management Module

PURPOSE: Business logic layer for order operations.
         Orchestrates validation, client interaction, and response formatting.

WHAT THIS MODULE DOES:
- Coordinates between validators and API client
- Formats order requests for the API
- Processes API responses into user-friendly output
- Handles order-specific error cases
- Provides high-level order placement functions
"""

from typing import Dict, Optional, Any
from .client import BinanceFuturesClient
from .validators import validate_all_inputs, ValidationError
from .logging_config import setup_logger


class OrderManager:
    """
    Manages order placement operations.
    
    PURPOSE: Provides a clean interface for placing orders with built-in
             validation and error handling.
    
    ATTRIBUTES:
        client: BinanceFuturesClient instance for API communication
        logger: Logger for order operations
    """
    
    def __init__(self, client: BinanceFuturesClient):
        """
        Initializes the order manager.
        
        PURPOSE: Sets up order manager with API client and logging.
        
        Args:
            client (BinanceFuturesClient): Initialized Binance client
        
        Example:
            manager = OrderManager(client)
        """
        self.client = client
        self.logger = setup_logger(__name__)
    
    def place_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float
    ) -> Optional[Dict[str, Any]]:
        """
        Places a MARKET order.
        
        PURPOSE: Execute an order immediately at the current market price.
                 Best for when you want guaranteed execution and price is less important.
        
        HOW IT WORKS:
        1. Validates inputs (symbol, side, quantity)
        2. Sends MARKET order to Binance
        3. Returns execution details
        
        MARKET ORDER CHARACTERISTICS:
        - Executes immediately
        - No price guarantee (gets best available price)
        - Very high fill rate
        - May have slippage in volatile markets
        
        Args:
            symbol (str): Trading pair (e.g., 'BTCUSDT')
            side (str): 'BUY' or 'SELL'
            quantity (float): Amount to trade
        
        Returns:
            Optional[Dict]: Order response with execution details
        
        Example:
            result = manager.place_market_order('BTCUSDT', 'BUY', 0.001)
            # Buys 0.001 BTC at current market price
        
        Raises:
            ValidationError: If inputs are invalid
            BinanceAPIException: If API rejects order
        """
        self.logger.info(f"Preparing MARKET order: {side} {quantity} {symbol}")
        
        # Validate all inputs before sending to API
        # This catches errors early and provides clear feedback
        try:
            validated = validate_all_inputs(
                symbol=symbol,
                side=side,
                order_type='MARKET',
                quantity=str(quantity),
                price=None  # MARKET orders don't need price
            )
        except ValidationError as e:
            self.logger.error(f"Validation failed: {e}")
            raise
        
        # Place order using client
        try:
            response = self.client.place_order(
                symbol=validated['symbol'],
                side=validated['side'],
                order_type=validated['order_type'],
                quantity=validated['quantity']
            )
            
            return response
        
        except Exception as e:
            self.logger.error(f"Failed to place MARKET order: {e}")
            raise
    
    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        time_in_force: str = 'GTC'
    ) -> Optional[Dict[str, Any]]:
        """
        Places a LIMIT order.
        
        PURPOSE: Execute an order only at a specified price or better.
                 Best for when you want price control and can wait for execution.
        
        HOW IT WORKS:
        1. Validates inputs including required price
        2. Sends LIMIT order to Binance
        3. Order sits in order book until filled or cancelled
        
        LIMIT ORDER CHARACTERISTICS:
        - Only fills at specified price or better
        - May never fill if price not reached
        - No slippage - you get your price or better
        - Good for planning entries/exits
        
        Args:
            symbol (str): Trading pair (e.g., 'BTCUSDT')
            side (str): 'BUY' or 'SELL'
            quantity (float): Amount to trade
            price (float): Desired execution price
            time_in_force (str): Order duration ('GTC', 'IOC', 'FOK')
                - GTC (Good Till Cancel): Stays active until filled or cancelled
                - IOC (Immediate or Cancel): Fill immediately or cancel
                - FOK (Fill or Kill): Fill entire order immediately or cancel
        
        Returns:
            Optional[Dict]: Order response
        
        Example:
            result = manager.place_limit_order('BTCUSDT', 'BUY', 0.001, 45000)
            # Places order to buy 0.001 BTC at $45,000 or lower
        
        Raises:
            ValidationError: If inputs are invalid
            BinanceAPIException: If API rejects order
        """
        self.logger.info(
            f"Preparing LIMIT order: {side} {quantity} {symbol} @ {price}"
        )
        
        # Validate all inputs
        try:
            validated = validate_all_inputs(
                symbol=symbol,
                side=side,
                order_type='LIMIT',
                quantity=str(quantity),
                price=str(price)
            )
        except ValidationError as e:
            self.logger.error(f"Validation failed: {e}")
            raise
        
        # Place order
        try:
            response = self.client.place_order(
                symbol=validated['symbol'],
                side=validated['side'],
                order_type=validated['order_type'],
                quantity=validated['quantity'],
                price=validated['price'],
                time_in_force=time_in_force
            )
            
            return response
        
        except Exception as e:
            self.logger.error(f"Failed to place LIMIT order: {e}")
            raise
    
    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        stop_price: float,
        time_in_force: str = 'GTC'
    ) -> Optional[Dict[str, Any]]:
        """
        Places a STOP_LIMIT order (BONUS FEATURE).
        
        PURPOSE: Advanced order type that combines stop and limit orders.
                 Useful for automated risk management and breakout strategies.
        
        HOW IT WORKS:
        1. Order waits inactive until market price hits stop_price
        2. When triggered, becomes a LIMIT order at specified price
        3. Then behaves like regular LIMIT order
        
        STOP_LIMIT ORDER CHARACTERISTICS:
        - Two prices: stop price (trigger) and limit price (execution)
        - Triggers when market reaches stop price
        - Then tries to fill at limit price
        - May not fill if price moves too fast after trigger
        
        USE CASES:
        - Stop Loss: Sell when price drops to protect profits
        - Buy Breakout: Buy when price breaks above resistance
        - Take Profit: Sell when target price reached
        
        Args:
            symbol (str): Trading pair
            side (str): 'BUY' or 'SELL'
            quantity (float): Amount to trade
            price (float): Limit price (price to execute at when triggered)
            stop_price (float): Trigger price (activates the order)
            time_in_force (str): Order duration after trigger
        
        Returns:
            Optional[Dict]: Order response
        
        Example - Stop Loss:
            # If you own BTC at $50,000 and want to limit losses
            result = manager.place_stop_limit_order(
                'BTCUSDT', 'SELL', 0.001,
                price=45000,      # Sell at $45,000
                stop_price=45500  # Trigger when price hits $45,500
            )
            # When BTC drops to $45,500, order activates and tries to sell at $45,000
        
        Example - Buy Breakout:
            # Want to buy if BTC breaks above $50,000 resistance
            result = manager.place_stop_limit_order(
                'BTCUSDT', 'BUY', 0.001,
                price=50500,      # Buy at $50,500
                stop_price=50000  # Trigger when price hits $50,000
            )
        
        Raises:
            ValidationError: If inputs are invalid
            BinanceAPIException: If API rejects order
        """
        self.logger.info(
            f"Preparing STOP_LIMIT order: {side} {quantity} {symbol} "
            f"@ {price} (stop: {stop_price})"
        )
        
        # Validate all inputs including stop price
        try:
            validated = validate_all_inputs(
                symbol=symbol,
                side=side,
                order_type='STOP_LIMIT',
                quantity=str(quantity),
                price=str(price),
                stop_price=str(stop_price)
            )
        except ValidationError as e:
            self.logger.error(f"Validation failed: {e}")
            raise
        
        # Additional validation: stop price should make sense for the side
        # For BUY stop limit: stop_price should be >= current price (buy on breakout)
        # For SELL stop limit: stop_price should be <= current price (sell on breakdown)
        # We'll log a warning but still allow the order
        if side == 'BUY' and stop_price < price:
            self.logger.warning(
                f"BUY STOP_LIMIT: stop_price ({stop_price}) is below limit price ({price}). "
                "This is unusual - typically stop_price should be >= limit price for BUY orders."
            )
        elif side == 'SELL' and stop_price > price:
            self.logger.warning(
                f"SELL STOP_LIMIT: stop_price ({stop_price}) is above limit price ({price}). "
                "This is unusual - typically stop_price should be <= limit price for SELL orders."
            )
        
        # Place order
        try:
            response = self.client.place_order(
                symbol=validated['symbol'],
                side=validated['side'],
                order_type=validated['order_type'],
                quantity=validated['quantity'],
                price=validated['price'],
                stop_price=validated['stop_price'],
                time_in_force=time_in_force
            )
            
            return response
        
        except Exception as e:
            self.logger.error(f"Failed to place STOP_LIMIT order: {e}")
            raise
    
    def format_order_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Formats API response for display.
        
        PURPOSE: Extracts key information from Binance's verbose response
                 and presents it in a clean, user-friendly format.
        
        HOW IT WORKS:
        1. Extracts important fields from response
        2. Calculates average price if available
        3. Formats into clean dictionary
        
        Args:
            response (Dict): Raw response from Binance API
        
        Returns:
            Dict: Formatted response with key fields
        
        Example Input (raw Binance response):
            {
                'orderId': 123456,
                'symbol': 'BTCUSDT',
                'status': 'FILLED',
                'executedQty': '0.001',
                'cumQuote': '45.23',
                ... (many more fields)
            }
        
        Example Output (formatted):
            {
                'order_id': 123456,
                'symbol': 'BTCUSDT',
                'side': 'BUY',
                'type': 'MARKET',
                'status': 'FILLED',
                'quantity': '0.001',
                'executed_qty': '0.001',
                'avg_price': '45230.00'
            }
        """
        # Extract key fields that users care about
        formatted = {
            'order_id': response.get('orderId'),
            'symbol': response.get('symbol'),
            'side': response.get('side'),
            'type': response.get('type'),
            'status': response.get('status'),
            'quantity': response.get('origQty'),
            'executed_qty': response.get('executedQty', '0'),
        }
        
        # Calculate average price if order was filled
        # cumQuote = total value in quote currency (USDT)
        # executedQty = total amount executed
        # avgPrice = cumQuote / executedQty
        executed_qty = float(response.get('executedQty', 0))
        if executed_qty > 0:
            cum_quote = float(response.get('cumQuote', 0))
            avg_price = cum_quote / executed_qty
            formatted['avg_price'] = f"{avg_price:.2f}"
        else:
            formatted['avg_price'] = 'N/A'
        
        # Include price for LIMIT orders
        if response.get('price'):
            formatted['price'] = response.get('price')
        
        # Include stop price for STOP_LIMIT orders
        if response.get('stopPrice'):
            formatted['stop_price'] = response.get('stopPrice')
        
        return formatted
    
    def get_order_summary(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> str:
        """
        Creates a human-readable order summary.
        
        PURPOSE: Generates a clear description of the order before placing it.
                 Helps user confirm they're placing the right order.
        
        Args:
            symbol, side, order_type, quantity, price, stop_price: Order parameters
        
        Returns:
            str: Formatted summary string
        
        Example Output:
            "MARKET Order: BUY 0.001 BTCUSDT"
            "LIMIT Order: BUY 0.001 BTCUSDT @ 45000.00"
            "STOP_LIMIT Order: SELL 0.001 BTCUSDT @ 45000.00 (Stop: 45500.00)"
        """
        summary = f"{order_type} Order: {side} {quantity} {symbol}"
        
        if price:
            summary += f" @ {price}"
        
        if stop_price:
            summary += f" (Stop: {stop_price})"
        
        return summary