import os
import time
from datetime import datetime

from dotenv import load_dotenv
import requests

load_dotenv()

API_KEY = os.getenv("EXCHANGE_API_KEY")
CACHE_DURATION = 600

_cached_data = None
_cache_timestamp = None


def get_usd_inr_rate():
    global _cached_data, _cache_timestamp
    
    current_time = time.time()
    
    if _cached_data is not None and _cache_timestamp is not None:
        if current_time - _cache_timestamp < CACHE_DURATION:
            return _cached_data
    
    if not API_KEY:
        return {
            "usd_inr_rate": None,
            "last_updated": None,
            "source": "ExchangeRate-API",
            "error": "API key not found in .env file"
        }
    
    url = f"https://v6.exchangerate-api.com/v6/{API_KEY}/pair/USD/INR"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("result") == "success":
            _cached_data = {
                "usd_inr_rate": data["conversion_rate"],
                "last_updated": datetime.now().isoformat(),
                "source": "ExchangeRate-API"
            }
            _cache_timestamp = current_time
            return _cached_data
        else:
            return {
                "usd_inr_rate": None,
                "last_updated": None,
                "source": "ExchangeRate-API",
                "error": data.get("error-type", "Unknown error")
            }
    except requests.RequestException as e:
        return {
            "usd_inr_rate": None,
            "last_updated": None,
            "source": "ExchangeRate-API",
            "error": str(e)
        }


if __name__ == "__main__":
    result = get_usd_inr_rate()
    print(result)
