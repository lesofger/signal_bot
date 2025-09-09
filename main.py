import requests
import json
import time
import yaml
from urllib.parse import parse_qs

def get_crypto_symbols():

    try:
        response = requests.get("http://crypto.thirdweb.network:8080/api/v2/coins/list")
        print(response.text)
        content_type = response.headers["Content-Type"]
        
        if content_type.startswith("application/json"):
            return json.loads(response.text)
        
        elif content_type.startswith("application/x-www-form-urlencoded"):
            return parse_qs(response.text)
        
        elif content_type.startswith("application/yaml"):
            return yaml.load(response.text, Loader=yaml.Loader)

    except requests.exceptions.RequestException as e:
        print(f"Error fetching symbols: {e}")
        return {}


def get_crypto_price(crypto_id):

    try:
        response = requests.get("https://api.coingecko.com/api/v3/simple/price?ids={crypto_id}&vs_currencies=usd")
        
        data = response.json()
        return data[crypto_id]["usd"]
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching {crypto_id} price: {e}")
        return None

def trade_action(crypto_symbol, price, threshold):
    if price < threshold:
        print(f"{crypto_symbol} price is ${price:.2f}. Buying!")
    elif price > threshold:
        print(f"{crypto_symbol} price is ${price:.2f}. Selling!")
    else:
        print(f"{crypto_symbol} price is ${price:.2f}. Holding!")

def main():
    print("Fetching list of available cryptocurrencies...")

    crypto_symbols = get_crypto_symbols()

    if not crypto_symbols:
        print("Failed to fetch available cryptocurrencies. Exiting.")
        return

    if isinstance(crypto_symbols, list):
        crypto_symbols = {coin['id']: coin['symbol'] for coin in crypto_symbols}
        print("Data parsed as JSON format with coins list.")

    elif isinstance(crypto_symbols, dict):
        if 'id' in crypto_symbols and 'symbol' in crypto_symbols:
            ids = crypto_symbols['id']
            symbols = crypto_symbols['symbol']
            crypto_symbols = {ids[i]: symbols[i] for i in range(len(ids))}
            print("Data parsed as URL-encoded format.")
        else:
            print("Unexpected data format received.")
            return

    else:
        print("Unknown data format received.")
        return

    print("\nAvailable Cryptocurrencies:")
    for idx, (crypto_id, symbol) in enumerate(crypto_symbols.items(), start=1):
        print(f"{idx}. {symbol.upper()}")

    try:
        selection = input("\nEnter the numbers of the cryptocurrencies you want to track (comma-separated): ")
        selected_indices = list(map(int, selection.split(',')))

        selected_cryptos = [list(crypto_symbols.items())[i-1] for i in selected_indices]

        thresholds = {}
        for crypto_id, symbol in selected_cryptos:
            thresholds[symbol] = float(input(f"\nEnter {symbol.upper()} buy/sell threshold: $"))

        while True:
            for crypto_id, symbol in selected_cryptos:
                print(f"\nFetching {symbol.upper()} price...")
                price = get_crypto_price(crypto_id)

                if price:
                    print(f"Current {symbol.upper()} price: ${price:.2f}")
                    trade_action(symbol, price, thresholds[symbol])
                else:
                    print(f"Failed to fetch {symbol.upper()} price.")

            time.sleep(10)

    except ValueError:
        print("Invalid input! Please enter valid numbers.")
        return

if __name__ == "__main__":
    main()
