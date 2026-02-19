"""Binance Futures API client wrapper."""

import os
import time
from binance.client import Client
from binance.exceptions import BinanceAPIException
from dotenv import load_dotenv
import logging

# Load variables from .env if present
load_dotenv()

logger = logging.getLogger(__name__)


class BinanceFuturesClient:
    """Wrapper for Binance Futures Testnet API client."""
    
    def __init__(self, require_auth: bool = True):
        """Initialize Binance Futures Testnet client.

        Args:
            require_auth: If True, missing API keys raise an error. If False, the
                client can be created without keys (public endpoints only).
        """
        self.api_key = os.getenv("BINANCE_API_KEY")
        self.secret_key = os.getenv("BINANCE_SECRET_KEY")
        self.base_url = os.getenv("BASE_URL", "https://testnet.binancefuture.com")
        
        self.require_auth = require_auth
        self.auth_enabled = bool(self.api_key and self.secret_key)
        if self.require_auth and not self.auth_enabled:
            raise ValueError("BINANCE_API_KEY and BINANCE_SECRET_KEY must be set as environment variables")
        
        # Initialize Binance client with testnet configuration
        self.client = Client(
            api_key=self.api_key if self.auth_enabled else None,
            api_secret=self.secret_key if self.auth_enabled else None,
            testnet=True  # Use testnet
        )

        # Best-effort sync of local timestamp with Binance Futures server
        # to avoid APIError(code=-1021): "Timestamp ... ahead of the server's time"
        if self.auth_enabled:
            try:
                server_time = self.client.futures_time()
                if isinstance(server_time, dict) and "serverTime" in server_time:
                    local_ms = int(time.time() * 1000)
                    offset = int(server_time["serverTime"]) - local_ms
                    # python-binance uses this offset when signing requests
                    self.client.timestamp_offset = offset
                    logger.info("Synchronized timestamp offset with Binance Futures server")
            except Exception as e:
                logger.warning(f"Failed to synchronize timestamp with Binance Futures server: {e}")
        
        if self.auth_enabled:
            logger.info("Binance Futures Testnet client initialized (auth enabled)")
        else:
            logger.info("Binance Futures Testnet client initialized (no auth; public endpoints only)")
    
    def get_client(self) -> Client:
        """Get the Binance client instance."""
        return self.client
    
    def test_connection(self) -> bool:
        """
        Test connection to Binance API.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            if not self.auth_enabled:
                logger.warning("Skipping authenticated connection test (missing API keys)")
                return False
            account_info = self.client.futures_account()
            logger.info("Successfully connected to Binance Futures Testnet")
            return True
        except BinanceAPIException as e:
            logger.error(f"API connection error: {e}")
            return False
        except Exception as e:
            logger.error(f"Connection error: {e}")
            return False
