"""
client.py — Binance Futures Testnet REST client.
Handles signing, request dispatch, and raw HTTP error mapping.
"""

import hashlib
import hmac
import time
import logging
from urllib.parse import urlencode

import requests

logger = logging.getLogger(__name__)

BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Raised when the Binance API returns an error response."""
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API error {code}: {message}")


class BinanceClient:
    """Thin wrapper around the Binance Futures Testnet REST API."""

    def __init__(self, api_key: str, api_secret: str, timeout: int = 10):
        self.api_key = api_key
        self.api_secret = api_secret.encode()
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _sign(self, params: dict) -> str:
        query = urlencode(params)
        return hmac.new(self.api_secret, query.encode(), hashlib.sha256).hexdigest()

    def _get(self, path: str, params: dict | None = None, signed: bool = False):
        params = params or {}
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["signature"] = self._sign(params)
        url = BASE_URL + path
        logger.debug("GET %s params=%s", url, {k: v for k, v in params.items() if k != "signature"})
        try:
            resp = self.session.get(url, params=params, timeout=self.timeout)
        except requests.RequestException as exc:
            logger.error("Network error on GET %s: %s", url, exc)
            raise
        return self._handle(resp)

    def _post(self, path: str, params: dict, signed: bool = True):
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["signature"] = self._sign(params)
        url = BASE_URL + path
        logger.debug("POST %s params=%s", url, {k: v for k, v in params.items() if k != "signature"})
        try:
            resp = self.session.post(url, data=params, timeout=self.timeout)
        except requests.RequestException as exc:
            logger.error("Network error on POST %s: %s", url, exc)
            raise
        return self._handle(resp)

    @staticmethod
    def _handle(resp: requests.Response) -> dict:
        logger.debug("Response [%s]: %s", resp.status_code, resp.text[:500])
        try:
            data = resp.json()
        except ValueError:
            resp.raise_for_status()
            return {}
        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            raise BinanceClientError(data["code"], data.get("msg", "unknown error"))
        resp.raise_for_status()
        return data

    # ------------------------------------------------------------------
    # Public API helpers
    # ------------------------------------------------------------------

    def get_exchange_info(self) -> dict:
        return self._get("/fapi/v1/exchangeInfo")

    def get_account(self) -> dict:
        return self._get("/fapi/v2/account", signed=True)

    def place_order(self, **kwargs) -> dict:
        """Place a futures order. kwargs are forwarded directly as POST params."""
        return self._post("/fapi/v1/order", params=kwargs)
