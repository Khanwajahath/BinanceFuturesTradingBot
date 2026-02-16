"""
Binance Futures API Client Module

PURPOSE: Handles all communication with Binance Futures Testnet API.
         Provides a clean interface for placing orders and querying account info.

WHAT THIS MODULE DOES:
- Authenticates requests using API key and secret
- Signs requests with HMAC-SHA256 (required by Binance for security)
- Sends HTTP requests to Binance API endpoints
- Handles API responses and errors
- Provides methods for: placing orders, checking account, getting exchange info
"""

import hmac
import hashlib
import time
from typing import Dict, Optional, Any
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
import requests

from .logging_config import setup_logger, log_api_request, log_api_response


class BinanceFuturesClient:
    """
    Wrapper for Binance Futures API communication.
    
    PURPOSE: Encapsulates all Binance API interactions in one place.
             Makes it easy to switch between testnet and mainnet.

    ATTRIBUTES:
        client: python-binance Client instance
        api_key: Your Binance API key
        api_secret: Your Binance API secret
        testnet: Whether using testnet (True) or mainnet (False)
        base_url: Base URL for API requests
        logger: Logger instance for this client
    """
    
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        """
        Initializes the Binance Futures client.
        
        PURPOSE: Sets up connection to Binance API with authentication.
        
        HOW IT WORKS:
        1. Stores API credentials securely
        2. Creates python-binance Client instance
        3. Configures for testnet or mainnet
        4. Sets up logging
        
        Args:
            api_key (str): Your Binance API key
            api_secret (str): Your Binance API secret  
            testnet (bool): True for testnet, False for mainnet (default: True)
        
        Example:
            client = BinanceFuturesClient(
                api_key="your_api_key_here",
                api_secret="your_secret_here",
                testnet=True
            )
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.testnet = testnet
        self.logger = setup_logger(__name__)
        
        # Configure base URL based on environment
        if testnet:
            # Testnet URL - safe for testing, uses fake money
            self.base_url = "https://testnet.binancefuture.com"
            self.logger.info("Initializing Binance Futures TESTNET client")
        else:
            # Production URL - REAL MONEY, use with caution!
            self.base_url = "https://fapi.binance.com"
            self.logger.warning("Initializing Binance Futures MAINNET client - REAL MONEY!")
        
        # Initialize python-binance client
        # This library handles a lot of low-level details for us
        try:
            self.client = Client(api_key, api_secret, testnet=testnet)
            # Point client to futures testnet
            if testnet:
                self.client.API_URL = self.base_url
            
            self.logger.info("Client initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize client: {e}")
            raise
    
    def _get_timestamp(self) -> int:
        """
        Gets current timestamp in milliseconds.
        
        PURPOSE: Binance requires timestamps on all requests to prevent replay attacks.
                 A request is only valid for a few seconds after the timestamp.
        
        Returns:
            int: Current Unix timestamp in milliseconds
        
        Example:
            1708088445123 (represents Feb 16, 2025 at 14:30:45.123)
        """
        return int(time.time() * 1000)
    
    def test_connection(self) -> bool:
        """
        Tests connection to Binance API.
        
        PURPOSE: Verifies that API credentials are valid and the connection works.
                 Good to call this before placing orders.
        
        HOW IT WORKS:
        1. Makes a simple request to get server time
        2. If successful, connection is working
        3. If fails, there's a network or credential issue
        
        Returns:
            bool: True if connection successful, False otherwise
        
        Example:
            if client.test_connection():
                print("Ready to trade!")
            else:
                print("Connection failed")
        """
        try:
            self.logger.info("Testing connection to Binance API...")
            
            # Get server time - simplest API call that doesn't require auth
            server_time = self.client.get_server_time()
            
            self.logger.info(f"Connection successful! Server time: {server_time['serverTime']}")
            return True
        
        except BinanceAPIException as e:
            # API returned an error (bad credentials, invalid request, etc.)
            self.logger.error(f"API Error during connection test: {e.status_code} - {e.message}")
            return False
        
        except BinanceRequestException as e:
            # Network error (no internet, can't reach Binance, etc.)
            self.logger.error(f"Request Error during connection test: {e}")
            return False
        
        except Exception as e:
            # Unexpected error
            self.logger.error(f"Unexpected error during connection test: {e}")
            return False
    
    def get_account_info(self) -> Optional[Dict[str, Any]]:
        """
        Retrieves futures account information.
        
        PURPOSE: Gets your account balance, positions, and other account details.
                 Useful for checking if you have enough balance before placing orders.
        
        HOW IT WORKS:
        1. Calls Binance futures account endpoint
        2. Returns data including:
           - Total wallet balance
           - Available balance
           - Open positions
           - Unrealized PnL (profit/loss)
        
        Returns:
            Optional[Dict]: Account information dict, or None if error
        
        Example Response:
            {
                'totalWalletBalance': '10000.00',
                'availableBalance': '9500.00',
                'positions': [...]
            }
        """
        try:
            self.logger.info("Fetching account information...")
            
            # Get futures account details
            account = self.client.futures_account()
            
            # Log relevant info (not all details to avoid clutter)
            self.logger.info(
                f"Account Balance: {account.get('totalWalletBalance')} USDT"
            )
            self.logger.debug(f"Full account data: {account}")
            
            return account
        
        except BinanceAPIException as e:
            self.logger.error(f"API Error fetching account info: {e.status_code} - {e.message}")
            return None
        
        except Exception as e:
            self.logger.error(f"Error fetching account info: {e}")
            return None
    
    def get_exchange_info(self, symbol: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Gets exchange trading rules and symbol information.
        
        PURPOSE: Retrieves important trading parameters like:
                 - Minimum order quantity
                 - Maximum order quantity
                 - Price tick size (minimum price increment)
                 - Quantity step size (minimum quantity increment)
        
        This is crucial for ensuring orders meet exchange requirements.
        
        HOW IT WORKS:
        1. Calls exchange info endpoint
        2. If symbol provided, filters to that symbol's rules
        3. Returns trading rules and constraints
        
        Args:
            symbol (Optional[str]): Specific symbol to get info for (e.g., 'BTCUSDT')
        
        Returns:
            Optional[Dict]: Exchange information, or None if error
        
        Example:
            info = client.get_exchange_info('BTCUSDT')
            # Returns min/max quantities, price filters, etc.
        """
        try:
            self.logger.info(f"Fetching exchange info for {symbol if symbol else 'all symbols'}...")
            
            # Get exchange information
            info = self.client.futures_exchange_info()
            
            # Filter to specific symbol if requested
            if symbol:
                for sym_info in info['symbols']:
                    if sym_info['symbol'] == symbol:
                        self.logger.debug(f"Symbol info for {symbol}: {sym_info}")
                        return sym_info
                
                self.logger.warning(f"Symbol {symbol} not found in exchange info")
                return None
            
            return info
        
        except BinanceAPIException as e:
            self.logger.error(f"API Error fetching exchange info: {e.status_code} - {e.message}")
            return None
        
        except Exception as e:
            self.logger.error(f"Error fetching exchange info: {e}")
            return None
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = 'GTC'
    ) -> Optional[Dict[str, Any]]:
        """
        Places an order on Binance Futures.
        
        PURPOSE: Main function to execute trades on the exchange.
                 Handles MARKET, LIMIT, and STOP_LIMIT orders.
        
        HOW IT WORKS:
        1. Builds order parameters based on order type
        2. Logs the request for tracking
        3. Sends order to Binance API
        4. Returns response with order details (ID, status, etc.)
        5. Handles any errors that occur
        
        Args:
            symbol (str): Trading pair (e.g., 'BTCUSDT')
            side (str): 'BUY' or 'SELL'
            order_type (str): 'MARKET', 'LIMIT', or 'STOP_LIMIT'
            quantity (float): Amount to trade
            price (Optional[float]): Limit price (required for LIMIT/STOP_LIMIT)
            stop_price (Optional[float]): Stop trigger price (for STOP_LIMIT)
            time_in_force (str): How long order stays active ('GTC', 'IOC', 'FOK')
                                 GTC = Good Till Cancel (stays until filled or cancelled)
                                 IOC = Immediate or Cancel
                                 FOK = Fill or Kill
        
        Returns:
            Optional[Dict]: Order response from Binance, or None if failed
        
        Example Response:
            {
                'orderId': 123456789,
                'symbol': 'BTCUSDT',
                'status': 'FILLED',
                'executedQty': '0.001',
                'avgPrice': '45230.50',
                ...
            }
        
        Raises:
            BinanceAPIException: If API returns an error
            BinanceRequestException: If network request fails
        """
        try:
            # Log what we're about to do
            self.logger.info(
                f"Placing {order_type} order: {side} {quantity} {symbol}" +
                (f" @ {price}" if price else "")
            )
            
            # Build base parameters required for all orders
            params = {
                'symbol': symbol,
                'side': side,
                'type': order_type,
                'quantity': quantity,
            }
            
            # Add type-specific parameters
            if order_type == 'LIMIT':
                # LIMIT orders need price and time in force
                if not price:
                    raise ValueError("Price required for LIMIT orders")
                params['price'] = price
                params['timeInForce'] = time_in_force
            
            elif order_type == 'STOP_LIMIT':
                # STOP_LIMIT orders need both stop price and limit price
                if not price or not stop_price:
                    raise ValueError("Both price and stop_price required for STOP_LIMIT orders")
                params['price'] = price
                params['stopPrice'] = stop_price
                params['timeInForce'] = time_in_force
            
            # MARKET orders don't need price - they execute at current market price
            
            # Log the request (before adding sensitive signature)
            log_api_request(self.logger, '/fapi/v1/order', params)
            
            # Send order to Binance using python-binance library
            # This handles signing the request automatically
            response = self.client.futures_create_order(**params)
            
            # Log successful response
            log_api_response(self.logger, '/fapi/v1/order', response, success=True)
            
            self.logger.info(
                f"Order placed successfully! Order ID: {response.get('orderId')}, "
                f"Status: {response.get('status')}"
            )
            
            return response
        
        except BinanceAPIException as e:
            # API rejected the order - could be:
            # - Insufficient balance
            # - Invalid quantity/price
            # - Symbol not trading
            # - Rate limit exceeded
            error_msg = f"Binance API Error: {e.status_code} - {e.message}"
            self.logger.error(error_msg)
            log_api_response(
                self.logger,
                '/fapi/v1/order',
                {'error': e.message, 'code': e.status_code},
                success=False
            )
            raise
        
        except BinanceRequestException as e:
            # Network error - connection issues
            error_msg = f"Request failed: {e}"
            self.logger.error(error_msg)
            raise
        
        except ValueError as e:
            # Our own validation error
            self.logger.error(f"Invalid order parameters: {e}")
            raise
        
        except Exception as e:
            # Unexpected error
            self.logger.error(f"Unexpected error placing order: {e}")
            raise
    
    def cancel_order(self, symbol: str, order_id: int) -> Optional[Dict[str, Any]]:
        """
        Cancels an open order.
        
        PURPOSE: Allows cancelling LIMIT or STOP_LIMIT orders that haven't filled yet.
                 MARKET orders execute immediately so can't be cancelled.
        
        HOW IT WORKS:
        1. Sends cancel request with symbol and order ID
        2. Returns cancellation confirmation
        
        Args:
            symbol (str): Trading pair (e.g., 'BTCUSDT')
            order_id (int): ID of order to cancel
        
        Returns:
            Optional[Dict]: Cancellation response, or None if failed
        
        Example:
            result = client.cancel_order('BTCUSDT', 123456789)
        """
        try:
            self.logger.info(f"Cancelling order {order_id} for {symbol}...")
            
            response = self.client.futures_cancel_order(
                symbol=symbol,
                orderId=order_id
            )
            
            self.logger.info(f"Order {order_id} cancelled successfully")
            return response
        
        except BinanceAPIException as e:
            self.logger.error(f"Error cancelling order: {e.status_code} - {e.message}")
            return None
        
        except Exception as e:
            self.logger.error(f"Error cancelling order: {e}")
            return None
    
    def get_order_status(self, symbol: str, order_id: int) -> Optional[Dict[str, Any]]:
        """
        Checks the status of an order.
        
        PURPOSE: Allows checking if an order was filled, partially filled, or still open.
        
        HOW IT WORKS:
        1. Queries order by ID
        2. Returns current status and execution details
        
        Args:
            symbol (str): Trading pair
            order_id (int): Order ID to check
        
        Returns:
            Optional[Dict]: Order status and details
        
        Example Status Values:
            - NEW: Order placed but not filled
            - PARTIALLY_FILLED: Some quantity filled
            - FILLED: Completely filled
            - CANCELED: Order was cancelled
            - REJECTED: Order rejected by exchange
        """
        try:
            self.logger.info(f"Checking status of order {order_id} for {symbol}...")
            
            response = self.client.futures_get_order(
                symbol=symbol,
                orderId=order_id
            )
            
            self.logger.info(
                f"Order {order_id} status: {response.get('status')}, "
                f"Filled: {response.get('executedQty')}/{response.get('origQty')}"
            )
            
            return response
        
        except BinanceAPIException as e:
            self.logger.error(f"Error getting order status: {e.status_code} - {e.message}")
            return None
        
        except Exception as e:
            self.logger.error(f"Error getting order status: {e}")
            return None