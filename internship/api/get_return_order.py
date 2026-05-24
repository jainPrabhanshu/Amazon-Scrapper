import json

import requests

from api.get_access_token import get_access_token

access_token = get_access_token()

# %%

ids = ["171-4840662-8398716"]

#%%

for id in ids:
    url = f"https://sellingpartnerapi-eu.amazon.com/orders/v0/orders/{id}"

    headers = {
        "accept": "application/json",
        "x-amz-access-token": access_token,
    }

    response = requests.get(url, headers=headers)

    print(json.dumps(response.json(), indent=2))
    print(response.status_code)

    url = url + "/orderItems"
    items_response = requests.get(url, headers=headers)

    print(json.dumps(items_response.json(), indent=2))
    print(response.status_code)

    url = "https://sellingpartnerapi-eu.amazon.com/fba/outbound/2020-07-01/returnReasonCodes"
    params = {
        "sellerSku": items_response.json()["payload"]["OrderItems"][0]["SellerSKU"],
        "marketplaceId": "A21TJRUUN4KGV",
        "sellerFulfillmentOrderId": items_response.json()["payload"]["OrderItems"][0]["OrderItemId"],
    }
    response = requests.get(url, headers=headers, params=params)

    print(json.dumps(response.json(), indent=2))
    print(response.status_code)
