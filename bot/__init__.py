"""
Bot Package Initialization

PURPOSE: Makes the 'bot' directory a Python package and exposes key classes.

This allows importing like:
    from bot import BinanceFuturesClient, OrderManager
"""

from .client import BinanceFuturesClient
from .orders import OrderManager
from .validators import ValidationError, validate_all_inputs
from .logging_config import setup_logger

__all__ = [
    'BinanceFuturesClient',
    'OrderManager',
    'ValidationError',
    'validate_all_inputs',
    'setup_logger'
]