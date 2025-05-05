import requests
import environs

env = environs.Env()
env.read_env()


def get_usd_to_uzs_rate():
    # url = "https://api.freecurrencyapi.com/v1/latest"
    url = env.str("CURRENCY_EXCHANGE_URL")
    params = {
        "apikey": "YOUR_API_KEY",  # Replace this with your actual API key
        "base_currency": "USD",
        "currencies": "UZS"
    }
    response = requests.get(url, params=params)
    data = response.json()
    return data["data"]["UZS"]
