import base64

import requests
import requests
import hmac
import hashlib
import json
import time
from vars import *


def get_sign(payload: dict, api_key: str) -> str:
    return hashlib.md5((base64.b64encode(json.dumps(payload).encode()).decode() + api_key).encode()).hexdigest()


def convert_crypto(amount, from_crypto, to_crypto="USDT"):
    response = requests.get(
        f"https://api.cryptomus.com/v1/exchange-rate/{from_crypto}/list",
    )

    result = response.json()["result"]

    for exchange in result:
        if [*exchange.values()][1] == to_crypto:
            return float([*exchange.values()][2]) * amount
    return


def create_payment(amount: float, currency, order_id: str = None,
                   network: str = None, to_currency: str = None,
                   url_callback: str = None, discount_percent: int = None) -> dict:
    payload = {
        "amount": str(amount),
        "currency": currency.upper(),
        "order_id": order_id or f"order_{int(time.time())}",
    }

    if network: payload["network"] = network.upper()
    if to_currency: payload["to_currency"] = to_currency.upper()
    if url_callback: payload["url_callback"] = url_callback
    if discount_percent: payload["discount_percent"] = discount_percent

    response = requests.post(
        "https://api.cryptomus.com/v1/payment",
        headers={
            "merchant": MERCHANT_UUID,
            "sign": get_sign(payload, PAYMENT_API_KEY),
            "Content-Type": "application/json"
        },
        json=payload
    )
    return response.json()["result"] if response.status_code == 200 else None


def payment_info(uuid):
    payload = {"uuid": uuid}

    response = requests.post(
        "https://api.cryptomus.com/v1/payment/info",
        headers={
            "merchant": MERCHANT_UUID,
            "sign": get_sign(payload, PAYMENT_API_KEY),
            "Content-Type": "application/json"
        },
        json=payload
    )

    return response.json()["result"] if response.status_code == 200 else None
