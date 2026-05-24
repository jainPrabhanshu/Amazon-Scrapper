import json

import requests

from api.get_access_token import get_access_token

# %%
access_token = get_access_token()

# %%

url = "https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/reports"

headers = {
    "accept": "application/json",
    "x-amz-access-token": access_token,
}
params = {"reportTypes": ["GET_BRAND_ANALYTICS_SEARCH_QUERY_PERFORMANCE_REPORT"]}

create_report_response = requests.get(url, headers=headers, params=params)

with open("data/report_status.json", "w") as w:
    w.write(json.dumps(create_report_response.json(), indent=2))

print(json.dumps(create_report_response.json()["reports"][0],indent=2))
