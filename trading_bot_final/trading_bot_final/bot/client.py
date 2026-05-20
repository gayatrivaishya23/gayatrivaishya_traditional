import hashlib
import hmac
import logging
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .logging_config import setup_logging

BASE_URL = "https://testnet.binancefuture.com"
RECV_WINDOW = 5000

setup_logging()
log = logging.getLogger("trading_bot.client")


class BinanceClientError(Exception):
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API error {code}: {message}")


class BinanceFuturesClient:

    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL):
        self.api_key = api_key.strip()
        self.api_secret = api_secret.strip()
        self.base_url = base_url.rstrip("/")
        self.session = self._build_session()

    @staticmethod
    def _build_session() -> requests.Session:
        session = requests.Session()
        retry = Retry(
            total=3,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        return session

    def _sign(self, query_string: str) -> str:
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _headers(self) -> Dict[str, str]:
        return {
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        }

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        log.debug("HTTP %s  %s", response.status_code, response.url)
        try:
            data = response.json()
        except ValueError:
            response.raise_for_status()
            return {}

        if isinstance(data, dict) and "code" in data and int(data["code"]) < 0:
            code = data.get("code", -1)
            msg = data.get("msg", "Unknown error")
            log.error("API error response | code=%s msg=%s", code, msg)
            raise BinanceClientError(int(code), msg)

        response.raise_for_status()
        log.debug("Response payload: %s", data)
        return data

    def get(self, path: str, params: Optional[Dict[str, Any]] = None, signed: bool = False) -> Any:
        params = params or {}
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["recvWindow"] = RECV_WINDOW
            query_string = urlencode(params)
            params["signature"] = self._sign(query_string)

        url = f"{self.base_url}{path}"
        log.debug("GET %s", url)
        try:
            resp = self.session.get(url, params=params, headers=self._headers(), timeout=10)
            return self._handle_response(resp)
        except requests.exceptions.ConnectionError as exc:
            log.error("Network failure: %s", exc)
            raise
        except requests.exceptions.Timeout as exc:
            log.error("Timeout: %s", exc)
            raise

    def post(self, path: str, params: Optional[Dict[str, Any]] = None, signed: bool = True) -> Any:
        params = params or {}
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["recvWindow"] = RECV_WINDOW
            query_string = urlencode(params)
            params["signature"] = self._sign(query_string)

        url = f"{self.base_url}{path}"
        safe = {k: v for k, v in params.items() if k not in ("signature", "timestamp")}
        log.info("POST %s  params=%s", url, safe)
        try:
            resp = self.session.post(url, params=params, headers=self._headers(), timeout=10)
            return self._handle_response(resp)
        except requests.exceptions.ConnectionError as exc:
            log.error("Network failure: %s", exc)
            raise
        except requests.exceptions.Timeout as exc:
            log.error("Timeout: %s", exc)
            raise

    def ping(self) -> bool:
        try:
            self.get("/fapi/v1/ping")
            return True
        except Exception:
            return False
