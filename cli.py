
#!/usr/bin/env python3
"""
Command-Line Interface for Binance Futures Trading Bot

PURPOSE: Provides user-friendly command-line interface for placing orders.
         Handles argument parsing, validation, and output formatting.

WHAT THIS MODULE DOES:
- Parses command-line arguments
- Loads API credentials from environment
- Creates and executes orders
- Displays results in a beautiful format
- Handles errors gracefully

USAGE EXAMPLES:
    # MARKET order
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
    
    # LIMIT order
    python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 45000
    
    # STOP_LIMIT order (bonus feature)
    python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 45000 --stop-price 45500
"""

import os
import sys
from typing import Optional
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint
from dotenv import load_dotenv

from bot import BinanceFuturesClient, OrderManager, ValidationError


# Initialize Typer app and Rich console for beautiful output
app = typer.Typer(
    help="🤖 Binance Futures Trading Bot - Place orders on testnet safely!",
    add_completion=False
)
console = Console()


def load_api_credentials() -> tuple[str, str]:
    """
    Loads API credentials from environment variables.
    
    PURPOSE: Securely loads API key and secret without hardcoding them.
             Supports .env file for convenience.
    
    HOW IT WORKS:
    1. Tries to load from .env file if present
    2. Reads from environment variables
    3. Validates that both key and secret exist
    4. Returns credentials
    
    Returns:
        tuple[str, str]: (api_key, api_secret)
    
    Raises:
        SystemExit: If credentials not found
    
    Environment Variables Required:
        BINANCE_API_KEY: Your Binance API key
        BINANCE_SECRET_KEY: Your Binance secret key
    """
    # Load .env file if it exists
    # This allows users to create a .env file with their credentials
    load_dotenv()
    
    # Try to get credentials from environment
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_SECRET_KEY')
    
    # Validate credentials exist
    if not api_key or not api_secret:
        console.print(
            "[bold red]Error:[/bold red] API credentials not found!",
            style="red"
        )
        console.print("\n[yellow]Please set the following environment variables:[/yellow]")
        console.print("  • BINANCE_API_KEY")
        console.print("  • BINANCE_SECRET_KEY")
        console.print("\n[blue]You can either:[/blue]")
        console.print("  1. Export them in your shell:")
        console.print("     [green]export BINANCE_API_KEY='your_key_here'[/green]")
        console.print("     [green]export BINANCE_SECRET_KEY='your_secret_here'[/green]")
        console.print("  2. Create a .env file in the project root:")
        console.print("     [green]BINANCE_API_KEY=your_key_here[/green]")
        console.print("     [green]BINANCE_SECRET_KEY=your_secret_here[/green]")
        sys.exit(1)
    
    return api_key, api_secret


def display_order_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None
):
    """
    Displays order details before execution.
    
    PURPOSE: Shows user what order will be placed so they can verify it's correct.
             Helps prevent mistakes.
    
    Args:
        symbol, side, order_type, quantity, price, stop_price: Order parameters
    
    Example Output:
        ╭─────────────── Order Summary ───────────────╮
        │ Symbol:      BTCUSDT                        │
        │ Side:        BUY                            │
        │ Type:        LIMIT                          │
        │ Quantity:    0.001                          │
        │ Price:       45000.00                       │
        ╰─────────────────────────────────────────────╯
    """
    # Create a table for clean display
    table = Table(show_header=False, box=None, padding=(0, 1))
    table.add_column("Field", style="cyan", width=12)
    table.add_column("Value", style="green")
    
    # Add order parameters
    table.add_row("Symbol:", symbol)
    table.add_row("Side:", side)
    table.add_row("Type:", order_type)
    table.add_row("Quantity:", str(quantity))
    
    if price:
        table.add_row("Price:", f"{price:.2f}")
    
    if stop_price:
        table.add_row("Stop Price:", f"{stop_price:.2f}")
    
    # Display in a nice panel
    console.print(Panel(table, title="[bold]Order Summary[/bold]", border_style="blue"))


def display_order_result(response: dict):
    """
    Displays order execution result.
    
    PURPOSE: Shows user the result of their order with all important details.
    
    Args:
        response (dict): Formatted order response from OrderManager
    
    Example Output:
        ╭────────────── Order Result ─────────────────╮
        │ ✅ Order Placed Successfully!               │
        │                                              │
        │ Order ID:    123456789                       │
        │ Status:      FILLED                          │
        │ Executed:    0.001 BTCUSDT                   │
        │ Avg Price:   45230.50                        │
        ╰──────────────────────────────────────────────╯
    """
    # Create result table
    table = Table(show_header=False, box=None, padding=(0, 1))
    table.add_column("Field", style="cyan", width=14)
    table.add_column("Value", style="white")
    
    # Add success indicator
    status = response.get('status', 'UNKNOWN')
    if status == 'FILLED':
        status_display = "[green]✅ FILLED[/green]"
    elif status == 'NEW':
        status_display = "[yellow]⏳ NEW (Pending)[/yellow]"
    elif status == 'PARTIALLY_FILLED':
        status_display = "[yellow]⏳ PARTIALLY FILLED[/yellow]"
    else:
        status_display = f"[blue]{status}[/blue]"
    
    # Add fields
    table.add_row("Order ID:", str(response.get('order_id', 'N/A')))
    table.add_row("Status:", status_display)
    table.add_row("Symbol:", response.get('symbol', 'N/A'))
    table.add_row("Side:", response.get('side', 'N/A'))
    table.add_row("Type:", response.get('type', 'N/A'))
    table.add_row("Quantity:", response.get('quantity', 'N/A'))
    table.add_row("Executed Qty:", response.get('executed_qty', '0'))
    
    if response.get('avg_price') and response.get('avg_price') != 'N/A':
        table.add_row("Avg Price:", response.get('avg_price'))
    
    if response.get('price'):
        table.add_row("Limit Price:", response.get('price'))
    
    if response.get('stop_price'):
        table.add_row("Stop Price:", response.get('stop_price'))
    
    # Display with success message
    console.print("\n")
    console.print(
        Panel(
            table,
            title="[bold green]✅ Order Result[/bold green]",
            border_style="green"
        )
    )


@app.command()
def place_order(
    symbol: str = typer.Option(
        ...,
        "--symbol", "-s",
        help="Trading pair symbol (e.g., BTCUSDT, ETHUSDT)",
        show_default=False
    ),
    side: str = typer.Option(
        ...,
        "--side",
        help="Order side: BUY or SELL",
        show_default=False
    ),
    order_type: str = typer.Option(
        ...,
        "--type", "-t",
        help="Order type: MARKET, LIMIT, or STOP_LIMIT",
        show_default=False
    ),
    quantity: float = typer.Option(
        ...,
        "--quantity", "-q",
        help="Quantity to trade (e.g., 0.001)",
        show_default=False
    ),
    price: Optional[float] = typer.Option(
        None,
        "--price", "-p",
        help="Price for LIMIT/STOP_LIMIT orders (required for these types)"
    ),
    stop_price: Optional[float] = typer.Option(
        None,
        "--stop-price",
        help="Stop trigger price for STOP_LIMIT orders (required for STOP_LIMIT)"
    ),
    time_in_force: str = typer.Option(
        "GTC",
        "--tif",
        help="Time in force: GTC (Good Till Cancel), IOC (Immediate or Cancel), FOK (Fill or Kill)"
    ),
    testnet: bool = typer.Option(
        True,
        "--testnet/--mainnet",
        help="Use testnet (safe, fake money) or mainnet (REAL MONEY!)"
    ),
    confirm: bool = typer.Option(
        True,
        "--confirm/--no-confirm",
        help="Ask for confirmation before placing order"
    )
):
    """
    Places an order on Binance Futures.
    
    PURPOSE: Main CLI command that users interact with.
             Orchestrates the entire order placement process.
    
    HOW IT WORKS:
    1. Loads API credentials
    2. Validates inputs
    3. Shows order summary
    4. Asks for confirmation (if enabled)
    5. Places order
    6. Displays result
    
    Examples:
        # MARKET order - buy Bitcoin
        python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
        
        # LIMIT order - buy Bitcoin at $45,000
        python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 45000
        
        # STOP_LIMIT order - sell Bitcoin if it drops to $45,500
        python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT \\
                      --quantity 0.001 --price 45000 --stop-price 45500
    """
    # Display header
    console.print("\n")
    console.print("=" * 60, style="bold blue")
    console.print("  🤖 BINANCE FUTURES TRADING BOT", style="bold cyan")
    console.print("=" * 60, style="bold blue")
    console.print("\n")
    
    # Warn if using mainnet
    if not testnet:
        console.print(
            Panel(
                "[bold red]⚠️  WARNING: MAINNET MODE - REAL MONEY! ⚠️[/bold red]\n"
                "You are about to place an order with REAL funds.\n"
                "Double-check everything before confirming!",
                border_style="red",
                title="[bold red]DANGER[/bold red]"
            )
        )
    else:
        console.print("[green]✅ Using TESTNET - Safe mode (fake money)[/green]\n")
    
    try:
        # Step 1: Load API credentials
        console.print("[cyan]Loading API credentials...[/cyan]")
        api_key, api_secret = load_api_credentials()
        console.print("[green]✓[/green] Credentials loaded\n")
        
        # Step 2: Initialize client
        console.print("[cyan]Initializing Binance client...[/cyan]")
        client = BinanceFuturesClient(api_key, api_secret, testnet=testnet)
        console.print("[green]✓[/green] Client initialized\n")
        
        # Step 3: Test connection
        console.print("[cyan]Testing connection to Binance...[/cyan]")
        if not client.test_connection():
            console.print("[red]✗[/red] Connection test failed!", style="red")
            console.print("[yellow]Please check your API credentials and network connection.[/yellow]")
            sys.exit(1)
        console.print("[green]✓[/green] Connection successful\n")
        
        # Step 4: Initialize order manager
        manager = OrderManager(client)
        
        # Step 5: Display order summary
        display_order_summary(symbol, side, order_type, quantity, price, stop_price)
        
        # Step 6: Ask for confirmation
        if confirm:
            console.print("\n")
            should_proceed = typer.confirm("Do you want to place this order?")
            if not should_proceed:
                console.print("[yellow]Order cancelled by user.[/yellow]")
                sys.exit(0)
        
        # Step 7: Place order based on type
        console.print("\n[cyan]Placing order...[/cyan]")
        
        if order_type.upper() == 'MARKET':
            response = manager.place_market_order(symbol, side, quantity)
        
        elif order_type.upper() == 'LIMIT':
            if not price:
                console.print(
                    "[bold red]Error:[/bold red] LIMIT orders require --price parameter",
                    style="red"
                )
                sys.exit(1)
            response = manager.place_limit_order(
                symbol, side, quantity, price, time_in_force
            )
        
        elif order_type.upper() == 'STOP_LIMIT':
            if not price or not stop_price:
                console.print(
                    "[bold red]Error:[/bold red] STOP_LIMIT orders require both "
                    "--price and --stop-price parameters",
                    style="red"
                )
                sys.exit(1)
            response = manager.place_stop_limit_order(
                symbol, side, quantity, price, stop_price, time_in_force
            )
        
        else:
            console.print(
                f"[bold red]Error:[/bold red] Unsupported order type: {order_type}",
                style="red"
            )
            sys.exit(1)
        
        # Step 8: Display result
        if response:
            formatted_response = manager.format_order_response(response)
            display_order_result(formatted_response)
            
            # Save response to file for reference
            console.print(
                "\n[blue]📝 Full response logged to logs/trading_bot_YYYY-MM-DD.log[/blue]"
            )
        else:
            console.print("[red]✗ Order placement failed![/red]", style="red")
            sys.exit(1)
    
    except ValidationError as e:
        # Input validation error
        console.print(f"\n[bold red]Validation Error:[/bold red] {e}", style="red")
        console.print("[yellow]Please check your input parameters.[/yellow]")
        sys.exit(1)
    
    except Exception as e:
        # Any other error
        console.print(f"\n[bold red]Error:[/bold red] {e}", style="red")
        console.print(
            "[yellow]Check the log file for more details: "
            "logs/trading_bot_YYYY-MM-DD.log[/yellow]"
        )
        sys.exit(1)


@app.command()
def account():
    """
    Displays account information.
    
    PURPOSE: Shows your account balance and positions.
             Useful for checking available funds before placing orders.
    
    Example:
        python cli.py account
    """
    console.print("\n")
    console.print("=" * 60, style="bold blue")
    console.print("  💼 ACCOUNT INFORMATION", style="bold cyan")
    console.print("=" * 60, style="bold blue")
    console.print("\n")
    
    try:
        # Load credentials and initialize client
        api_key, api_secret = load_api_credentials()
        client = BinanceFuturesClient(api_key, api_secret, testnet=True)
        
        # Get account info
        console.print("[cyan]Fetching account information...[/cyan]\n")
        account_info = client.get_account_info()
        
        if account_info:
            # Display balance
            table = Table(title="Account Balance", show_header=True)
            table.add_column("Field", style="cyan")
            table.add_column("Value", style="green")
            
            table.add_row("Total Wallet Balance", f"{account_info.get('totalWalletBalance', 'N/A')} USDT")
            table.add_row("Available Balance", f"{account_info.get('availableBalance', 'N/A')} USDT")
            table.add_row("Total Unrealized PnL", f"{account_info.get('totalUnrealizedProfit', 'N/A')} USDT")
            
            console.print(table)
            console.print("\n[blue]Full details logged to logs/trading_bot_YYYY-MM-DD.log[/blue]")
        else:
            console.print("[red]Failed to fetch account information[/red]")
    
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}", style="red")
        sys.exit(1)


@app.command()
def symbols():
    """
    Lists available trading symbols.
    
    PURPOSE: Shows which trading pairs are available on Binance Futures.
    
    Example:
        python cli.py symbols
    """
    console.print("\n")
    console.print("=" * 60, style="bold blue")
    console.print("  📊 AVAILABLE SYMBOLS", style="bold cyan")
    console.print("=" * 60, style="bold blue")
    console.print("\n")
    
    try:
        api_key, api_secret = load_api_credentials()
        client = BinanceFuturesClient(api_key, api_secret, testnet=True)
        
        console.print("[cyan]Fetching exchange information...[/cyan]\n")
        exchange_info = client.get_exchange_info()
        
        if exchange_info:
            symbols = [s['symbol'] for s in exchange_info.get('symbols', [])]
            console.print(f"[green]Found {len(symbols)} trading pairs:[/green]\n")
            
            # Display in columns
            for i in range(0, len(symbols), 4):
                row = symbols[i:i+4]
                console.print("  ".join(f"{s:12}" for s in row))
        else:
            console.print("[red]Failed to fetch symbols[/red]")
    
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}", style="red")
        sys.exit(1)


def main():
    """
    Main entry point for the CLI application.
    
    PURPOSE: Runs the Typer app when script is executed.
    """
    app()


if __name__ == "__main__":
    main()