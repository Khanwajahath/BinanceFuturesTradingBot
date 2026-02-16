"""
Logging Configuration Module

PURPOSE: Centralizes logging setup for the entire trading bot application.
         Ensures all API requests, responses, and errors are properly tracked.

WHAT THIS MODULE DOES:
- Creates log files in a 'logs/' directory
- Sets up both file and console logging
- Formats log messages with timestamps and severity levels
- Provides a function to get loggers for different modules
"""

import logging
import os
from datetime import datetime
from pathlib import Path


def setup_logger(name: str, log_level: int = logging.INFO) -> logging.Logger:
    """
    Creates and configures a logger instance for a specific module.
    
    PURPOSE: Each module (client, orders, CLI) gets its own logger to track
             what it's doing. This makes debugging much easier.
    
    HOW IT WORKS:
    1. Creates a 'logs/' directory if it doesn't exist
    2. Creates a log file named with today's date
    3. Sets up formatting with timestamps
    4. Configures both file and console output
    
    Args:
        name (str): Name of the logger (usually __name__ from calling module)
        log_level (int): Minimum severity level to log (DEBUG, INFO, WARNING, ERROR)
    
    Returns:
        logging.Logger: Configured logger instance ready to use
    
    Example:
        logger = setup_logger(__name__)
        logger.info("This message goes to both file and console")
    """
    
    # Create logs directory if it doesn't exist
    # This prevents errors when trying to write log files
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Generate log filename with current date for easy organization
    # Example: logs/trading_bot_2025-02-16.log
    log_filename = log_dir / f"trading_bot_{datetime.now().strftime('%Y-%m-%d')}.log"
    
    # Get or create logger instance
    # If logger already exists, this returns the existing one
    logger = logging.getLogger(name)
    logger.setLevel(log_level)
    
    # Prevent duplicate handlers if this function is called multiple times
    if logger.handlers:
        return logger
    
    # FORMAT 1: Detailed format for log files
    # Includes everything needed to debug issues later
    # Example: 2025-02-16 14:30:45 - bot.client - INFO - Placing order...
    file_formatter = logging.Formatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # FORMAT 2: Simpler format for console output
    # Makes it easier to read in terminal
    # Example: [INFO] Placing order...
    console_formatter = logging.Formatter(
        fmt='[%(levelname)s] %(message)s'
    )
    
    # FILE HANDLER: Writes all logs to file
    # This creates a permanent record of all bot activity
    file_handler = logging.FileHandler(log_filename)
    file_handler.setLevel(logging.DEBUG)  # Log everything to file
    file_handler.setFormatter(file_formatter)
    
    # CONSOLE HANDLER: Shows important logs in terminal
    # Only shows INFO and above to avoid cluttering the screen
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_formatter)
    
    # Attach both handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


def log_api_request(logger: logging.Logger, endpoint: str, params: dict):
    """
    Logs outgoing API requests in a standardized format.
    
    PURPOSE: Creates a clear record of what we're asking the Binance API to do.
             Essential for debugging failed orders or unexpected behavior.
    
    HOW IT WORKS:
    - Sanitizes sensitive data (removes signature from logs)
    - Formats parameters in readable way
    - Uses DEBUG level for detailed tracking
    
    Args:
        logger: The logger instance to use
        endpoint (str): API endpoint being called (e.g., '/fapi/v1/order')
        params (dict): Request parameters being sent
    
    Example:
        log_api_request(logger, '/fapi/v1/order', {'symbol': 'BTCUSDT', 'side': 'BUY'})
    """
    # Create a copy to avoid modifying original params
    safe_params = params.copy()
    
    # Remove signature from logs for security
    # We don't want signatures in log files
    if 'signature' in safe_params:
        safe_params['signature'] = '***HIDDEN***'
    
    logger.debug(f"API Request to {endpoint}")
    logger.debug(f"Parameters: {safe_params}")


def log_api_response(logger: logging.Logger, endpoint: str, response: dict, success: bool = True):
    """
    Logs API responses from Binance.
    
    PURPOSE: Records what the API returned so we can verify orders were placed
             correctly and debug any issues.
    
    HOW IT WORKS:
    - Logs successful responses at INFO level
    - Logs errors at ERROR level for visibility
    - Includes the full response for debugging
    
    Args:
        logger: The logger instance to use
        endpoint (str): API endpoint that responded
        response (dict): Response data from API
        success (bool): Whether the request succeeded
    
    Example:
        log_api_response(logger, '/fapi/v1/order', response_data, success=True)
    """
    level = logging.INFO if success else logging.ERROR
    status = "Success" if success else "Error"
    
    logger.log(level, f"API Response from {endpoint} - {status}")
    logger.debug(f"Response data: {response}")