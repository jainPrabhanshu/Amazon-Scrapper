from curl_cffi import requests

r = requests.get(
    "https://example.com",
    ssl_options={"ssl_version": "TLSv1.2"}
)
print(r.status_code)
