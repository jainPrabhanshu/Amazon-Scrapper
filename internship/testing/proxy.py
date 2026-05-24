import httpx
import json
from settings.config import proxies

#%%

# client = httpx.Client()
# res = client.get("https://www.httpbin.org/get")
# print(res.text)

#%%

for pincode in proxies:
    try:
        res = httpx.get("https://www.httpbin.org/get", proxy=proxies[pincode], timeout=3)
        print(json.loads(res.text)["origin"])
    except Exception as e:
        print(e)
        print(proxies[pincode])


