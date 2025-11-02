# utils.py
import json
import os
import time
import requests
import logging
from tenacity import retry, wait_exponential, stop_after_attempt

CHECKPOINT_FILE = "checkpoint.json"

# Setting up logging
logger = logging.getLogger(__name__)


def load_checkpoint():
    if not os.path.exists(CHECKPOINT_FILE):
        return {}
    with open(CHECKPOINT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_checkpoint(data):
    with open(CHECKPOINT_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)

class RetryAfterError(Exception):
    pass

@retry(wait=wait_exponential(multiplier=1, min=2, max=60), stop=stop_after_attempt(5))
def safe_get(url, params=None, timeout=10, headers=None):

    response = requests.get(url, params=params, timeout=timeout, headers=headers)
    status = response.status_code

    # Handle Too Many Requests (429)
    if status == 429:
        retry_after = response.headers.get("Retry-After")
        if retry_after:
            try:
                wait_time = int(retry_after)
                logger.warning(f"Server says to wait {wait_time} seconds before retrying.")
                time.sleep(wait_time)
            except Exception:
                logger.warning(f"Retry-After header not readable: {retry_after}")
        # Raise custom error to trigger retry by tenacity
        raise RetryAfterError("429 Too Many Requests")

    # Handle Server Errors (500) 
    if status >= 500:
        raise Exception(f"Server error {status}")

    # Handle Client Errors (400+) 
    response.raise_for_status()

    return response
