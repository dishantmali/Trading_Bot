# Binance Futures Testnet Trading Bot

A Python CLI application for placing MARKET and LIMIT orders on Binance Futures Testnet (USDT-M). This bot provides a clean, reusable structure with proper logging and error handling.

## Features

- ✅ Place MARKET and LIMIT orders on Binance Futures Testnet
- ✅ Support both BUY and SELL orders
- ✅ Input validation via CLI arguments
- ✅ Structured code with separation of concerns
- ✅ Comprehensive logging to file
- ✅ Robust error handling
- ✅ Clear output formatting

## Prerequisites

- Python 3.8 or higher
- Binance Futures Testnet account
- API Key and Secret Key from Binance Futures Testnet

## Setup

### 1. Clone or Download the Project

```bash
cd trading_bot
```

### 2. Create a Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Credentials

Set the following **environment variables** in your shell/session:

- `BINANCE_API_KEY`
- `BINANCE_SECRET_KEY`

**Windows (PowerShell, current session):**

```powershell
$env:BINANCE_API_KEY="your_testnet_api_key_here"
$env:BINANCE_SECRET_KEY="your_testnet_secret_key_here"
```

**Mac/Linux (bash/zsh, current session):**

```bash
export BINANCE_API_KEY="your_testnet_api_key_here"
export BINANCE_SECRET_KEY="your_testnet_secret_key_here"
```

Get your API credentials from the Binance Futures Testnet site (`https://testnet.binancefuture.com`).

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance API wrapper
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # Input validation
│   ├── logging_config.py  # Logging setup
│   └── cli.py             # CLI entry point
├── logs/
│   └── app.log           # Log file (auto-generated)
├── .env.example          # Example environment file
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## Architecture (high-level)

- **CLI layer** (`bot/cli.py`): parses args, prints request summary, validates inputs, orchestrates the flow.
- **API/client layer** (`bot/client.py`): builds the Binance Futures testnet client and checks connectivity.
- **Order layer** (`bot/orders.py`): places MARKET/LIMIT orders, formats responses, and performs an optional balance guardrail.
- **Validation** (`bot/validators.py`): validates and normalizes all inputs.
- **Logging** (`bot/logging_config.py`): logs to `logs/app.log` + console.

### Flow diagram

```
cli.py
  -> validators.py (validate inputs)
  -> client.py (create authenticated client)
  -> client.py (test_connection)
  -> orders.py (optional balance check)
  -> orders.py (futures_create_order)
  -> orders.py (format + print response)
  -> logs/app.log (requests/responses/errors)
```

## Usage

### Place a MARKET Order

```bash
python bot/cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Place a LIMIT Order

```bash
python bot/cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 30000
```

### Dry-run (no API keys required)

Validate inputs and print the request summary without placing an order:

```bash
python bot/cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01 --dry-run
```

### Command Line Arguments

- `--symbol` (required): Trading symbol (e.g., BTCUSDT, ETHUSDT)
- `--side` (required): Order side - BUY or SELL
- `--type` (required): Order type - MARKET or LIMIT
- `--quantity` (required): Order quantity (e.g., 0.01)
- `--price` (optional): Order price (required for LIMIT orders)
- `--dry-run` (optional): Validate inputs only; do not call Binance
- `--no-balance-check` (optional): Skip balance guardrail

### Example Output

```
==================================================
ORDER REQUEST SUMMARY
==================================================
Symbol: BTCUSDT
Side: BUY
Type: MARKET
Quantity: 0.01
==================================================

==================================================
ORDER RESPONSE
==================================================
Order ID: 12345678
Symbol: BTCUSDT
Side: BUY
Type: MARKET
Status: FILLED
Quantity: 0.01
Executed Quantity: 0.01
Average Price: 45000.50
Update Time: 1234567890123
==================================================

[SUCCESS] Order placed successfully!
```

## Logging

All API requests, responses, and errors are logged to `logs/app.log`. The log file includes:
- Timestamps
- Request details
- Response details
- Error messages (stack traces are **opt-in**)

Logs are also printed to the console for immediate feedback.

### Stack traces (optional)

By default, logs are kept clean (no traceback spam) for easier review/submission.  
To enable stack traces in logs, set:

```
LOG_TRACEBACKS=1
```

## Error Handling

The bot handles various error scenarios:
- Invalid input validation (empty fields, wrong types, etc.)
- API connection errors
- Binance API errors (invalid credentials, insufficient balance, etc.)
- Network failures
- Unexpected errors

All errors are logged with detailed information and displayed to the user with clear messages.

## Assumptions

1. **Testnet Environment**: This bot is designed for Binance Futures Testnet only. Do not use production API keys.

2. **USDT-M Futures**: The bot works with USDT-Margined futures contracts.

3. **Order Types**: Currently supports MARKET and LIMIT orders only.

4. **Time in Force**: LIMIT orders use GTC (Good Till Cancel) by default.

5. **Logging**: Logs are written to `logs/app.log` and console output.

6. **Environment Variables**: API credentials are read from standard OS environment variables.

## Testing

After setup, test the bot with small quantities:

1. **Test MARKET order:**
   ```bash
   python bot/cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
   ```

2. **Test LIMIT order:**
   ```bash
   python bot/cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000
   ```

3. **Check logs:**
   ```bash
   cat logs/app.log
   ```
   (On Windows: `type logs\app.log`)

## Troubleshooting

### "BINANCE_API_KEY and BINANCE_SECRET_KEY must be set"
- Ensure `BINANCE_API_KEY` and `BINANCE_SECRET_KEY` are set in your environment (see Setup section)
- Ensure there are no extra spaces/quotes in the values
- If you just want to validate inputs, run with `--dry-run`

### "Failed to connect to Binance Futures Testnet"
- Verify your API keys are correct
- Check your internet connection
- Ensure you're using testnet API keys (not mainnet)

### "Price is required for LIMIT orders"
- LIMIT orders require a `--price` argument
- Make sure to include `--price` when using `--type LIMIT`

### "Validation Error"
- Check that symbol, side, and type are valid
- Ensure quantity is a positive number
- Verify price is provided for LIMIT orders

## License

This project is created for educational and testing purposes.

## Contact

For issues or questions, please refer to the assignment submission guidelines.
