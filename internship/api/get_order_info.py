import json

import requests

from api.get_access_token import get_access_token

access_token = get_access_token()

# %%

ids = ["405-7678006-7136338", "407-8499249-7092358"]

# %%

for id in ids:
    url = f"https://sellingpartnerapi-eu.amazon.com/orders/v0/orders/{id}"

    headers = {
        "accept": "application/json",
        "x-amz-access-token": access_token,
    }
    params = {
        "MarketplaceIds": "A21TJRUUN4KGV",
        # "CreatedAfter": "2025-02-01T00:00:00Z",  # Adjust date as needed
        # "OrderStatuses": "Shipped",
        "MaxResultsPerPage": 100,
    }

    response = requests.get(url, headers=headers, params=params)

    print(json.dumps(response.json(), indent=2))
    print(response.status_code)

    url = url + "/orderItems"
    response = requests.get(url, headers=headers)

    print(json.dumps(response.json(), indent=2))
    print(response.status_code)
