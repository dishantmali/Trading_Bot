"""CLI entry point for the trading bot."""

import argparse
import sys
import logging
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from bot.client import BinanceFuturesClient
from bot.orders import place_order, format_order_response, OrderError
from bot.validators import validate_order_inputs, ValidationError
from bot.logging_config import setup_logging, include_tracebacks

logger = setup_logging()


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot - Place MARKET and LIMIT orders",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  MARKET order:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
  
  LIMIT order:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 30000
        """
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate inputs and print request without placing an order (no API keys required)"
    )

    parser.add_argument(
        "--no-balance-check",
        action="store_true",
        help="Skip balance guardrail checks before placing an order"
    )
    
    parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        help="Trading symbol (e.g., BTCUSDT)"
    )
    
    parser.add_argument(
        "--side",
        type=str,
        required=True,
        choices=["BUY", "SELL"],
        help="Order side: BUY or SELL"
    )
    
    parser.add_argument(
        "--type",
        type=str,
        required=True,
        choices=["MARKET", "LIMIT"],
        dest="order_type",
        help="Order type: MARKET or LIMIT"
    )
    
    parser.add_argument(
        "--quantity",
        type=str,
        required=True,
        help="Order quantity (e.g., 0.01)"
    )
    
    parser.add_argument(
        "--price",
        type=str,
        default=None,
        help="Order price (required for LIMIT orders)"
    )
    
    return parser.parse_args()


def main():
    """Main CLI entry point."""
    try:
        # Parse arguments
        args = parse_arguments()
        
        logger.info("=" * 60)
        logger.info("Binance Futures Testnet Trading Bot")
        logger.info("=" * 60)
        
        # Print order request summary
        print("\n" + "=" * 50)
        print("ORDER REQUEST SUMMARY")
        print("=" * 50)
        print(f"Symbol: {args.symbol}")
        print(f"Side: {args.side}")
        print(f"Type: {args.order_type}")
        print(f"Quantity: {args.quantity}")
        if args.price:
            print(f"Price: {args.price}")
        print("=" * 50 + "\n")
        
        # Validate inputs
        try:
            validated = validate_order_inputs(
                symbol=args.symbol,
                side=args.side,
                order_type=args.order_type,
                quantity=args.quantity,
                price=args.price
            )
        except ValidationError as e:
            error_msg = f"Validation Error: {str(e)}"
            logger.error(error_msg)
            print(f"[ERROR] {error_msg}")
            sys.exit(1)
        
        if args.dry_run:
            print("[DRY-RUN] Inputs validated. No order was sent (API keys not required).")
            logger.info("Dry-run completed successfully")
            sys.exit(0)

        # Initialize Binance client (authenticated)
        try:
            binance_client = BinanceFuturesClient(require_auth=True)
            client = binance_client.get_client()
        except Exception as e:
            error_msg = (
                f"Failed to initialize Binance client: {str(e)}. "
                "If you want to run without API keys, use --dry-run."
            )
            logger.error(error_msg)
            print(f"[ERROR] {error_msg}")
            sys.exit(1)

        # Test connection (authenticated endpoint)
        if not binance_client.test_connection():
            error_msg = "Failed to connect to Binance Futures Testnet"
            logger.error(error_msg)
            print(f"[ERROR] {error_msg}")
            sys.exit(1)
        
        # Place order
        try:
            response = place_order(
                client=client,
                symbol=validated["symbol"],
                side=validated["side"],
                order_type=validated["order_type"],
                quantity=validated["quantity"],
                price=validated["price"],
                check_balance=not args.no_balance_check,
            )
            
            # Format and print response
            formatted_response = format_order_response(response)
            print(formatted_response)
            
            # Success message
            print("[SUCCESS] Order placed successfully!")
            logger.info("Order placement completed successfully")
            
        except OrderError as e:
            error_msg = f"Order Error: {str(e)}"
            logger.error(error_msg)
            print(f"[ERROR] {error_msg}")
            sys.exit(1)
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            if include_tracebacks():
                logger.exception(error_msg)
            else:
                logger.error(error_msg)
            print(f"[ERROR] {error_msg}")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("Operation cancelled by user")
        print("\n[WARNING] Operation cancelled by user")
        sys.exit(0)
    except Exception as e:
        error_msg = f"Fatal error: {str(e)}"
        if include_tracebacks():
            logger.exception(error_msg)
        else:
            logger.error(error_msg)
        print(f"[ERROR] {error_msg}")
        sys.exit(1)


if __name__ == "__main__":
    main()
