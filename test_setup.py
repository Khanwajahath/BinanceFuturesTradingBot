#!/usr/bin/env python3
"""
Setup Verification Script

PURPOSE: Verifies that the trading bot is properly configured and can connect to Binance.
         Run this before placing your first order to ensure everything works.

WHAT THIS SCRIPT DOES:
1. Checks Python version
2. Verifies all dependencies are installed
3. Checks for API credentials
4. Tests connection to Binance
5. Displays account information
6. Verifies logging is working

USAGE:
    python test_setup.py
"""

import sys
import os
from pathlib import Path

# Colors for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'


def print_success(message):
    """Prints a success message in green."""
    print(f"{Colors.GREEN}✓ {message}{Colors.END}")


def print_error(message):
    """Prints an error message in red."""
    print(f"{Colors.RED}✗ {message}{Colors.END}")


def print_warning(message):
    """Prints a warning message in yellow."""
    print(f"{Colors.YELLOW}⚠ {message}{Colors.END}")


def print_info(message):
    """Prints an info message in blue."""
    print(f"{Colors.BLUE}ℹ {message}{Colors.END}")


def print_header(message):
    """Prints a bold header."""
    print(f"\n{Colors.BOLD}{message}{Colors.END}")
    print("=" * 60)


def test_python_version():
    """
    Verifies Python version is 3.8 or higher.
    
    PURPOSE: Ensures the bot can run on this Python version.
    """
    print_header("1. Checking Python Version")
    
    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"
    
    if version.major >= 3 and version.minor >= 8:
        print_success(f"Python {version_str} - Compatible")
        return True
    else:
        print_error(f"Python {version_str} - Incompatible")
        print_warning("Python 3.8 or higher required")
        return False


def test_dependencies():
    """
    Verifies all required packages are installed.
    
    PURPOSE: Checks that pip install -r requirements.txt was successful.
    """
    print_header("2. Checking Dependencies")
    
    required_packages = {
        'binance': 'python-binance',
        'typer': 'typer',
        'dotenv': 'python-dotenv',
        'rich': 'rich',
        'requests': 'requests',
        'colorama': 'colorama'
    }
    
    all_installed = True
    
    for module_name, package_name in required_packages.items():
        try:
            __import__(module_name)
            print_success(f"{package_name} installed")
        except ImportError:
            print_error(f"{package_name} NOT installed")
            all_installed = False
    
    if not all_installed:
        print_warning("\nSome packages are missing. Run:")
        print_info("pip install -r requirements.txt")
    
    return all_installed


def test_credentials():
    """
    Checks if API credentials are configured.
    
    PURPOSE: Verifies .env file exists or environment variables are set.
    """
    print_header("3. Checking API Credentials")
    
    # Try to load .env file
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_SECRET_KEY')
    
    if api_key and api_secret:
        print_success("API credentials found")
        print_info(f"API Key: {api_key[:10]}...{api_key[-4:]}")
        return True
    else:
        print_error("API credentials NOT found")
        print_warning("\nCreate a .env file with:")
        print_info("BINANCE_API_KEY=your_key_here")
        print_info("BINANCE_SECRET_KEY=your_secret_here")
        print_warning("\nOr export as environment variables:")
        print_info("export BINANCE_API_KEY='your_key_here'")
        print_info("export BINANCE_SECRET_KEY='your_secret_here'")
        return False


def test_connection():
    """
    Tests connection to Binance API.
    
    PURPOSE: Verifies API credentials work and network is accessible.
    """
    print_header("4. Testing Connection to Binance")
    
    try:
        from bot import BinanceFuturesClient
        from dotenv import load_dotenv
        
        load_dotenv()
        api_key = os.getenv('BINANCE_API_KEY')
        api_secret = os.getenv('BINANCE_SECRET_KEY')
        
        if not api_key or not api_secret:
            print_error("Cannot test connection - credentials not found")
            return False
        
        client = BinanceFuturesClient(api_key, api_secret, testnet=True)
        
        if client.test_connection():
            print_success("Connection to Binance Testnet successful")
            return True
        else:
            print_error("Connection failed")
            print_warning("Check your API credentials and network connection")
            return False
    
    except Exception as e:
        print_error(f"Connection test failed: {e}")
        return False


def test_account_access():
    """
    Tests retrieving account information.
    
    PURPOSE: Verifies API has necessary permissions and displays balance.
    """
    print_header("5. Checking Account Access")
    
    try:
        from bot import BinanceFuturesClient
        from dotenv import load_dotenv
        
        load_dotenv()
        api_key = os.getenv('BINANCE_API_KEY')
        api_secret = os.getenv('BINANCE_SECRET_KEY')
        
        if not api_key or not api_secret:
            print_error("Cannot access account - credentials not found")
            return False
        
        client = BinanceFuturesClient(api_key, api_secret, testnet=True)
        account = client.get_account_info()
        
        if account:
            print_success("Account access successful")
            print_info(f"Total Balance: {account.get('totalWalletBalance', 'N/A')} USDT")
            print_info(f"Available Balance: {account.get('availableBalance', 'N/A')} USDT")
            return True
        else:
            print_error("Failed to retrieve account information")
            return False
    
    except Exception as e:
        print_error(f"Account access failed: {e}")
        return False


def test_logging():
    """
    Tests logging system.
    
    PURPOSE: Verifies logs directory can be created and written to.
    """
    print_header("6. Checking Logging System")
    
    try:
        from bot.logging_config import setup_logger
        
        # Create test logger
        logger = setup_logger('test')
        logger.info("Test log message")
        
        # Check if logs directory exists
        logs_dir = Path('logs')
        if logs_dir.exists():
            print_success("Logs directory exists")
            
            # Find log files
            log_files = list(logs_dir.glob('*.log'))
            if log_files:
                print_success(f"Found {len(log_files)} log file(s)")
                print_info(f"Latest: {log_files[-1].name}")
            else:
                print_warning("No log files yet (will be created on first run)")
            
            return True
        else:
            print_warning("Logs directory will be created on first run")
            return True
    
    except Exception as e:
        print_error(f"Logging test failed: {e}")
        return False


def test_validators():
    """
    Tests input validation system.
    
    PURPOSE: Verifies validators are working correctly.
    """
    print_header("7. Testing Input Validators")
    
    try:
        from bot.validators import (
            validate_symbol,
            validate_side,
            validate_order_type,
            validate_quantity,
            ValidationError
        )
        
        # Test valid inputs
        tests = [
            (lambda: validate_symbol('BTCUSDT'), 'Symbol validation'),
            (lambda: validate_side('BUY'), 'Side validation'),
            (lambda: validate_order_type('MARKET'), 'Order type validation'),
            (lambda: validate_quantity('0.001'), 'Quantity validation'),
        ]
        
        all_passed = True
        for test_func, test_name in tests:
            try:
                test_func()
                print_success(test_name)
            except Exception as e:
                print_error(f"{test_name}: {e}")
                all_passed = False
        
        # Test invalid input handling
        try:
            validate_quantity('-1')
            print_error("Validator should reject negative quantity")
            all_passed = False
        except ValidationError:
            print_success("Negative quantity rejection")
        
        return all_passed
    
    except Exception as e:
        print_error(f"Validator test failed: {e}")
        return False


def main():
    """
    Main test runner.
    
    PURPOSE: Runs all tests and provides summary.
    """
    print(f"\n{Colors.BOLD}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}  Binance Futures Trading Bot - Setup Verification{Colors.END}")
    print(f"{Colors.BOLD}{'='*60}{Colors.END}\n")
    
    tests = [
        test_python_version,
        test_dependencies,
        test_credentials,
        test_connection,
        test_account_access,
        test_logging,
        test_validators
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print_error(f"Test crashed: {e}")
            results.append(False)
    
    # Print summary
    print_header("Summary")
    
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print_success(f"All tests passed! ({passed}/{total})")
        print_info("\n✨ Your bot is ready to use! Try:")
        print_info("python cli.py account")
    else:
        print_warning(f"Some tests failed ({passed}/{total} passed)")
        print_info("\nFix the issues above and run this script again")
    
    print(f"\n{Colors.BOLD}{'='*60}{Colors.END}\n")


if __name__ == "__main__":
    main()