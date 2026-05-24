import httpx
from parsel import Selector
import json

AMAZON_IN_URL = "https://www.amazon.in/"
AMAZON_ADDRESS_CHANGE_URL = (
    "https://www.amazon.in/portal-migration/hz/glow/address-change"
)
AMAZON_CSRF_TOKEN_URL = "https://www.amazon.in//portal-migration/hz/glow/get-rendered-address-selections?storeContext=generic&pageType=Gateway&actionSource=desktop-modal"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 6.1; Win64; x64; rv:47.0) Gecko/20100101 Firefox/47.0"
)
REQUEST_HEADERS = {"Accept-Language": "en", "User-Agent": USER_AGENT}

client = httpx.Client()

res = client.get("https://www.amazon.in/gp/history")
content = Selector(res.text)


acp_token = content.xpath(
    '//*[@id="end-of-filtered-list"]/parent::div/@data-acp-params'
).get()
acp_data_path = content.xpath(
    '//*[@id="end-of-filtered-list"]/parent::div/@data-acp-path'
).get()
acp_tracking = content.xpath(
    '//*[@id="end-of-filtered-list"]/parent::div/@data-acp-tracking'
).get() or ""
print(acp_token)
print(acp_data_path)
print(acp_tracking)

acp_headers = {
    "x-amz-acp-params": acp_token,
    "user-agent": USER_AGENT,
}

res = client.post(
    f"https://www.amazon.in{acp_data_path}disableClickStreamTracking",
    params=json.loads(acp_tracking),
    headers=acp_headers,
)



data = content.xpath(
    "//span[@id='nav-global-location-data-modal-action']/@data-a-modal"
).get()
if not (data or acp_token):
    raise ValueError("Invalid page content")
json_data = json.loads(data)


headers = {
    "anti-csrftoken-a2z": json_data["ajaxHeaders"]["anti-csrftoken-a2z"],
    "user-agent": USER_AGENT,
}

response = client.get(
    url=AMAZON_CSRF_TOKEN_URL,
    headers=headers,
)
content = Selector(text=response.text)
csrf_token = content.re_first(r'CSRF_TOKEN : "(.+?)"')
headers = {
    "anti-csrftoken-a2z": csrf_token,
    "user-agent": USER_AGENT,
}
response = client.post(
    url=AMAZON_ADDRESS_CHANGE_URL,
    data={
        "locationType": "LOCATION_INPUT",
        "zipCode": "160047",
        "storeContext": "generic",
        "deviceType": "web",
        "pageType": "Gateway",
        "actionSource": "glow",
    },
    headers=headers,
)
assert response.json()["isValidAddress"], "Invalid change response"
if response.json()["successful"] != 1:
    raise ValueError("Change not successful")


response = client.get(
    url=AMAZON_IN_URL,
    headers=REQUEST_HEADERS,
)
content = Selector(text=response.text)
location_label = (content.css("span#glow-ingress-line2::text").get() or "").strip()

assert "160047" in location_label
