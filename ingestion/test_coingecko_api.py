import requests

url = (
    "https://api.coingecko.com/api/v3/coins/markets"
    "?vs_currency=usd"
    "&order=market_cap_desc"
    "&per_page=10"
    "&page=1"
    "&sparkline=false"
)

response = requests.get(url)

print("Status Code:", response.status_code)

data = response.json() #list of dict

#print(data[0].keys())

transformed_data = [] #as actual data has 26+ columns, copying required columns as defined in 
#postgres table i.e

for coin in data: #accessing each dict
    transformed_data.append( #copying the required columns
        {
            "coin_id": coin["id"],
            "symbol": coin["symbol"],
            "coin_name": coin["name"],
            "current_price": coin["current_price"],
            "market_cap": coin["market_cap"],
            "total_volume": coin["total_volume"],
            "price_change_percentage_24h": coin["price_change_percentage_24h"],
        }
    )

print(transformed_data[0])