import requests
import environs
from django.core.cache import cache

env = environs.Env()
env.read_env()

RATE_CACHE_KEY = "usd_to_uzs_rate"
RATE_CACHE_SECONDS = 30 * 60
RATE_REQUEST_TIMEOUT = 5


def get_usd_to_uzs_rate():
    """
    Returns the USD to UZS rate from the exchange API, cached for 30 minutes.

    Example:
        >>> get_usd_to_uzs_rate()
        '12850.00'
    """
    rate = cache.get(RATE_CACHE_KEY)
    if rate is None:
        response = requests.get(env.str("CURRENCY_EXCHANGE_URL"), timeout=RATE_REQUEST_TIMEOUT)
        response.raise_for_status()
        rate = response.json()[0]["Rate"]
        cache.set(RATE_CACHE_KEY, rate, RATE_CACHE_SECONDS)
    return rate
