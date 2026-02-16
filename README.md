# 🤖 Binance Futures Trading Bot

A production-ready Python application for placing orders on Binance Futures Testnet (USDT-M). Features clean architecture, comprehensive logging, robust error handling, and an intuitive command-line interface.

## ✨ Features

### Core Features (Requirements)
- ✅ **Market Orders** - Execute immediately at current market price
- ✅ **Limit Orders** - Execute at specified price or better
- ✅ **Buy & Sell** - Full support for both long and short positions
- ✅ **CLI Interface** - User-friendly command-line interface with Typer
- ✅ **Input Validation** - Comprehensive validation with helpful error messages
- ✅ **Structured Logging** - Detailed logs of all operations to file
- ✅ **Error Handling** - Graceful handling of API, network, and validation errors
- ✅ **Clean Architecture** - Separated concerns (client, orders, validators, CLI)

### Bonus Features
- 🎁 **Stop-Limit Orders** - Advanced order type for automated risk management
- 🎁 **Enhanced UX** - Beautiful terminal output with Rich library
- 🎁 **Account Info** - Check balance and positions
- 🎁 **Symbol Listing** - View available trading pairs
- 🎁 **Confirmation Prompts** - Prevent accidental order placement

## 📋 Prerequisites

Before you begin, ensure you have:

1. **Python 3.8 or higher**
   ```bash
   python --version  # Should show 3.8+
   ```

2. **Binance Futures Testnet Account**
   - Visit https://testnet.binancefuture.com
   - Sign up for a free account (no real money required)
   - Generate API credentials:
     1. Log in to testnet
     2. Go to API Management
     3. Create new API key
     4. Save your API Key and Secret Key securely

3. **Basic Understanding**
   - Command-line basics
   - Trading terminology (orders, symbols, etc.)
   - Environment variables

## 🚀 Installation

### Step 1: Clone or Download

```bash
# If you have git
git clone <repository-url>
cd trading_bot

# Or download and extract the ZIP file, then:
cd trading_bot
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Linux/Mac:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `python-binance` - Official Binance API library
- `typer` - Modern CLI framework
- `python-dotenv` - Environment variable management
- `rich` - Beautiful terminal formatting
- `requests` - HTTP library
- `colorama` - Cross-platform colored terminal text

### Step 4: Configure API Credentials

Create a `.env` file in the project root:

```bash
# Create .env file
touch .env  # Linux/Mac
# Or create manually on Windows
```

Add your credentials to `.env`:

```env
BINANCE_API_KEY=your_api_key_here
BINANCE_SECRET_KEY=your_secret_key_here
```

**⚠️ IMPORTANT:** Never commit the `.env` file to version control!

Alternative: Export as environment variables:
```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_SECRET_KEY="your_secret_key_here"
```

## 📖 Usage

### Basic Command Structure

```bash
python cli.py [COMMAND] [OPTIONS]
```

### Available Commands

1. **place-order** - Place a trading order (default command)
2. **account** - View account balance and information
3. **symbols** - List available trading pairs

### Required Options for Orders

- `--symbol` or `-s` - Trading pair (e.g., BTCUSDT, ETHUSDT)
- `--side` - Order direction (BUY or SELL)
- `--type` or `-t` - Order type (MARKET, LIMIT, or STOP_LIMIT)
- `--quantity` or `-q` - Amount to trade

### Optional Options

- `--price` or `-p` - Price (required for LIMIT and STOP_LIMIT)
- `--stop-price` - Stop trigger price (required for STOP_LIMIT)
- `--tif` - Time in force (GTC, IOC, or FOK) [default: GTC]
- `--no-confirm` - Skip confirmation prompt
- `--testnet/--mainnet` - Choose environment [default: testnet]

## 📝 Examples

### Example 1: Market Order (Buy Bitcoin)

**Command:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**What this does:**
- Buys 0.001 BTC
- Executes immediately at current market price
- Uses testnet (safe, fake money)

**Expected Output:**
```
==============================================================
  🤖 BINANCE FUTURES TRADING BOT
==============================================================

✅ Using TESTNET - Safe mode (fake money)

Loading API credentials...
✓ Credentials loaded

Initializing Binance client...
✓ Client initialized

Testing connection to Binance...
✓ Connection successful

╭────────────── Order Summary ──────────────╮
│ Symbol:      BTCUSDT                      │
│ Side:        BUY                          │
│ Type:        MARKET                       │
│ Quantity:    0.001                        │
╰───────────────────────────────────────────╯

Do you want to place this order? [y/n]: y

Placing order...

╭────────────── Order Result ───────────────╮
│ Order ID:    123456789                    │
│ Status:      ✅ FILLED                    │
│ Symbol:      BTCUSDT                      │
│ Side:        BUY                          │
│ Type:        MARKET                       │
│ Quantity:    0.001                        │
│ Executed Qty: 0.001                       │
│ Avg Price:   45230.50                     │
╰───────────────────────────────────────────╯

📝 Full response logged to logs/trading_bot_2025-02-16.log
```

### Example 2: Limit Order (Sell Ethereum at Specific Price)

**Command:**
```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 2500
```

**What this does:**
- Sells 0.01 ETH
- Only executes if price reaches $2,500 or higher
- Order waits in order book until filled or cancelled

**Expected Output:**
```
╭────────────── Order Summary ──────────────╮
│ Symbol:      ETHUSDT                      │
│ Side:        SELL                         │
│ Type:        LIMIT                        │
│ Quantity:    0.01                         │
│ Price:       2500.00                      │
╰───────────────────────────────────────────╯

Do you want to place this order? [y/n]: y

Placing order...

╭────────────── Order Result ───────────────╮
│ Order ID:    987654321                    │
│ Status:      ⏳ NEW (Pending)             │
│ Symbol:      ETHUSDT                      │
│ Side:        SELL                         │
│ Type:        LIMIT                        │
│ Quantity:    0.01                         │
│ Executed Qty: 0                           │
│ Limit Price: 2500.00                      │
╰───────────────────────────────────────────╯
```

### Example 3: Stop-Limit Order (Stop Loss) - BONUS FEATURE

**Scenario:** You own BTC at $50,000 and want to limit losses if price drops.

**Command:**
```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT \
              --quantity 0.001 --price 45000 --stop-price 45500
```

**What this does:**
- If BTC price drops to $45,500 (stop price), order activates
- Then tries to sell at $45,000 (limit price) or better
- Helps protect against further losses

### Example 4: Skip Confirmation

For automated scripts or when you're confident:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --no-confirm
```

### Example 5: Check Account Balance

```bash
python cli.py account
```

**Output:**
```
==============================================================
  💼 ACCOUNT INFORMATION
==============================================================

Fetching account information...

┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┓
┃ Field                 ┃ Value         ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━┩
│ Total Wallet Balance  │ 10000.00 USDT │
│ Available Balance     │ 9500.00 USDT  │
│ Total Unrealized PnL  │ 50.00 USDT    │
└───────────────────────┴───────────────┘
```

### Example 6: List Available Symbols

```bash
python cli.py symbols
```

## 🏗️ Project Structure

```
trading_bot/
├── bot/                        # Main bot package
│   ├── __init__.py            # Package initialization
│   ├── client.py              # Binance API client
│   ├── orders.py              # Order management logic
│   ├── validators.py          # Input validation
│   └── logging_config.py      # Logging configuration
├── cli.py                     # Command-line interface
├── requirements.txt           # Python dependencies
├── .env                       # API credentials (create this)
├── .env.example              # Example env file
├── logs/                      # Log files (auto-created)
│   └── trading_bot_YYYY-MM-DD.log
└── README.md                  # This file
```

## 📊 Understanding Order Types

### Market Order
- **Execution:** Immediate
- **Price:** Current market price
- **Use when:** You want guaranteed execution
- **Risk:** Price may vary slightly (slippage)

### Limit Order
- **Execution:** Only at specified price or better
- **Price:** Your specified limit price
- **Use when:** You want price control
- **Risk:** May never fill if price doesn't reach your target

### Stop-Limit Order (Bonus)
- **Trigger:** Activates at stop price
- **Execution:** Limit order at specified price
- **Use when:** Risk management, breakouts
- **Risk:** May not fill if price moves too fast

## 📝 Logging

All operations are logged to `logs/trading_bot_YYYY-MM-DD.log`.

**Log Levels:**
- `DEBUG` - Detailed information (API requests, responses)
- `INFO` - General information (order placed, connection success)
- `WARNING` - Warning messages (unusual conditions)
- `ERROR` - Error messages (API errors, validation failures)

**Example Log Entries:**
```
2025-02-16 14:30:45 - bot.client - INFO - Initializing Binance Futures TESTNET client
2025-02-16 14:30:46 - bot.client - INFO - Client initialized successfully
2025-02-16 14:30:47 - bot.client - INFO - Connection successful! Server time: 1708088447000
2025-02-16 14:30:50 - bot.orders - INFO - Preparing MARKET order: BUY 0.001 BTCUSDT
2025-02-16 14:30:50 - bot.client - DEBUG - API Request to /fapi/v1/order
2025-02-16 14:30:50 - bot.client - DEBUG - Parameters: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.001}
2025-02-16 14:30:51 - bot.client - INFO - Order placed successfully! Order ID: 123456789, Status: FILLED
```

## ⚠️ Error Handling

The bot handles various error scenarios:

### Validation Errors
```
Validation Error: Quantity must be positive. Got: -0.001
Please check your input parameters.
```

### API Errors
```
Binance API Error: -2010 - Insufficient balance
```

### Network Errors
```
Request failed: Connection timeout
Check the log file for more details
```

### Missing Credentials
```
Error: API credentials not found!
Please set the following environment variables:
  • BINANCE_API_KEY
  • BINANCE_SECRET_KEY
```

## 🔧 Troubleshooting

### Problem: "API credentials not found"
**Solution:** Create `.env` file with your credentials or export environment variables.

### Problem: "Connection test failed"
**Solutions:**
- Check your internet connection
- Verify API keys are correct
- Ensure you're using testnet credentials for testnet

### Problem: "Insufficient balance"
**Solution:** Log in to https://testnet.binancefuture.com and add testnet funds to your account.

### Problem: "Invalid symbol format"
**Solution:** Use correct format like BTCUSDT, ETHUSDT (no spaces, dashes, or lowercase).

### Problem: Order not filling (LIMIT)
**Solution:** This is normal for LIMIT orders. Check current market price. Order only fills when price reaches your limit.

## 🧪 Testing

### Manual Testing Workflow

1. **Test Connection:**
   ```bash
   python cli.py account
   ```

2. **Place Small Market Order:**
   ```bash
   python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
   ```

3. **Check Logs:**
   ```bash
   cat logs/trading_bot_$(date +%Y-%m-%d).log
   ```

4. **Place Limit Order:**
   ```bash
   python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000
   ```

5. **Test Stop-Limit:**
   ```bash
   python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT \
                 --quantity 0.001 --price 45000 --stop-price 45500
   ```

## 📚 Code Architecture

### Layer 1: CLI (`cli.py`)
- **Purpose:** User interaction
- **Responsibilities:**
  - Parse command-line arguments
  - Display formatted output
  - Handle user confirmations
  - Call order manager

### Layer 2: Order Manager (`bot/orders.py`)
- **Purpose:** Business logic
- **Responsibilities:**
  - Validate order parameters
  - Format requests
  - Call API client
  - Process responses

### Layer 3: API Client (`bot/client.py`)
- **Purpose:** Binance communication
- **Responsibilities:**
  - Authenticate requests
  - Send HTTP requests
  - Handle API responses
  - Manage errors

### Layer 4: Validators (`bot/validators.py`)
- **Purpose:** Input validation
- **Responsibilities:**
  - Validate symbols, sides, types
  - Validate quantities and prices
  - Provide helpful error messages

### Layer 5: Logging (`bot/logging_config.py`)
- **Purpose:** Operation tracking
- **Responsibilities:**
  - Configure file and console logging
  - Format log messages
  - Standardize API request/response logging

## 🔐 Security Notes

1. **Never commit `.env` file** - Add it to `.gitignore`
2. **Use testnet** - Practice with fake money first
3. **API key permissions** - Only grant necessary permissions
4. **Mainnet warning** - Bot warns when using real money
5. **Log security** - Logs hide sensitive signatures

## 🎯 Assumptions

1. **Testnet Default:** Bot uses testnet by default for safety
2. **USDT-M Futures:** Designed for USDT-margined perpetual contracts
3. **GTC Default:** Orders use "Good Till Cancel" time-in-force by default
4. **Environment Variables:** API credentials stored in environment, not hardcoded
5. **Logging:** All operations logged for audit trail
6. **Confirmation:** User confirmation required by default (can be disabled)

## 📦 Dependencies Explained

- **python-binance (1.0.19):** Official Binance API client
  - Handles authentication
  - Provides high-level API methods
  - Manages request signing

- **typer (0.12.3):** Modern CLI framework
  - Type hints for validation
  - Automatic help generation
  - Rich terminal integration

- **python-dotenv (1.0.0):** Environment variable loader
  - Loads credentials from `.env` file
  - Keeps secrets out of code

- **rich (13.7.0):** Terminal formatting
  - Colored output
  - Tables and panels
  - Progress indicators

- **requests (2.31.0):** HTTP library
  - Backup for direct API calls
  - Error handling

- **colorama (0.4.6):** Cross-platform colors
  - Works on Windows
  - Terminal color support

## 🚀 Advanced Usage

### Custom Time in Force

```bash
# Immediate or Cancel - fill immediately or cancel
python cli.py --symbol BTCUSDT --side BUY --type LIMIT \
              --quantity 0.001 --price 45000 --tif IOC

# Fill or Kill - fill entire order immediately or cancel
python cli.py --symbol BTCUSDT --side BUY --type LIMIT \
              --quantity 0.001 --price 45000 --tif FOK
```

### Batch Orders (Script)

Create a bash script for multiple orders:

```bash
#!/bin/bash
# batch_orders.sh

python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 45000 --no-confirm
python cli.py --symbol ETHUSDT --side BUY --type LIMIT --quantity 0.01 --price 2400 --no-confirm
python cli.py --symbol BNBUSDT --side BUY --type LIMIT --quantity 0.1 --price 300 --no-confirm
```

## 🐛 Known Limitations

1. **Order Modification:** Bot doesn't support modifying existing orders (must cancel and recreate)
2. **Position Management:** Doesn't track or manage open positions
3. **Risk Management:** No built-in stop-loss or take-profit automation
4. **Rate Limits:** No explicit rate limiting (relies on Binance client)
5. **Market Data:** Doesn't fetch current prices or order book

## 🤝 Contributing

To extend this bot:

1. **Add new order types:** Extend `OrderManager` class
2. **Add new validators:** Add functions to `validators.py`
3. **Add CLI commands:** Add new commands to `cli.py` using `@app.command()`
4. **Improve logging:** Enhance `logging_config.py`

## 📄 License

This is educational software. Use at your own risk. Not financial advice.

## ⚡ Quick Reference

### Common Symbols
- BTCUSDT - Bitcoin/USDT
- ETHUSDT - Ethereum/USDT
- BNBUSDT - Binance Coin/USDT
- ADAUSDT - Cardano/USDT
- SOLUSDT - Solana/USDT

### Order Status Meanings
- **NEW** - Order placed, waiting to fill
- **FILLED** - Order completely filled
- **PARTIALLY_FILLED** - Some quantity filled
- **CANCELED** - Order was cancelled
- **REJECTED** - Order rejected by exchange

### Time in Force Options
- **GTC** (Good Till Cancel) - Stays active until filled or manually cancelled
- **IOC** (Immediate or Cancel) - Fill immediately or cancel unfilled portion
- **FOK** (Fill or Kill) - Fill entire order immediately or cancel it all

---

**Ready to trade?** Start with the account command to check your balance!

```bash
python cli.py account
```

**Questions or issues?** Check the logs in `logs/trading_bot_YYYY-MM-DD.log`

**Happy Trading! 🚀📈**