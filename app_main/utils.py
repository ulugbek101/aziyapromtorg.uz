import requests
import environs

env = environs.Env()
env.read_env()


def get_usd_to_uzs_rate():
    url = env.str("CURRENCY_EXCHANGE_URL")
    response = requests.get(url)
    data = response.json()
    return data[0]["Rate"]
