import json
import time
import httpx

from parsel import Selector

from ranking_no_history.scrapper.captcha import check_oops_page, solve_captcha
from ranking_no_history.config import (
    AMAZON_ADDRESS_CHANGE_URL,
    AMAZON_IN_URL,
    AMAZON_CSRF_TOKEN_URL,
    AMAZON_IN_HISTORY_URL,
)


def get_amazon_content(
    client: httpx.Client, start_url: str, REQUEST_HEADERS: dict
) -> str | None:
    retry = True
    count = 0
    response = ""
    while retry and count < 5:
        retry = False
        response = client.get(url=start_url, headers=REQUEST_HEADERS)
        content = Selector(response.text)
        res = check_oops_page(content)
        if res:
            retry = True
            count += 1
            continue
        res = solve_captcha(client, content, REQUEST_HEADERS)
        if res:
            retry = True
            continue

    if count == 5:
        return None
    return response.text if response != "" else ""


def turn_off_tracking(client: httpx.Client, content: Selector, USER_AGENT: str):
    acp_token = content.xpath(
        '//*[@id="end-of-filtered-list"]/parent::div/@data-acp-params'
    ).get()
    acp_data_path = content.xpath(
        '//*[@id="end-of-filtered-list"]/parent::div/@data-acp-path'
    ).get()
    acp_tracking = (
        content.xpath(
            '//*[@id="end-of-filtered-list"]/parent::div/@data-acp-tracking'
        ).get()
        or ""
    )

    acp_headers = {
        "x-amz-acp-params": acp_token,
        "user-agent": USER_AGENT,
    }

    res = client.post(
        f"https://www.amazon.in{acp_data_path}disableClickStreamTracking",
        params=json.loads(acp_tracking),
        headers=acp_headers,
    )

    assert res.status_code == 200, "Failed to turn off tracking"


def get_ajax_token(content: Selector):
    data = content.xpath(
        "//span[@id='nav-global-location-data-modal-action']/@data-a-modal"
    ).get()
    if not data:
        raise ValueError("Invalid page content")
    json_data = json.loads(data)
    return json_data["ajaxHeaders"]["anti-csrftoken-a2z"]


def get_session_id(content: Selector):
    session_id = content.re_first(r'session: \{id: "(.+?)"')
    if not session_id:
        raise ValueError("Session id not found")
    return session_id


def get_token(content: Selector):
    csrf_token = content.re_first(r'CSRF_TOKEN : "(.+?)"')
    if not csrf_token:
        raise ValueError("CSRF token not found")
    return csrf_token


def send_change_location_request(client: httpx.Client, zip_code: str, headers: dict):
    response = client.post(
        url=AMAZON_ADDRESS_CHANGE_URL,
        data={
            "locationType": "LOCATION_INPUT",
            "zipCode": zip_code,
            "storeContext": "generic",
            "deviceType": "web",
            "pageType": "Gateway",
            "actionSource": "glow",
        },
        headers=headers,
    )
    assert response.json()["isValidAddress"], "Invalid change response"
    assert response.json()["successful"] == 1, "Invalid change response"


def get_session_cookies(
    client: httpx.Client, zip_code: str, USER_AGENT: str, REQUEST_HEADERS: dict
) -> None:
    retry = True
    retry_count = 0
    while retry and retry_count < 10:
        if retry_count == 5:
            time.sleep(20)
        retry = False
        try:
            response = client.get(url=AMAZON_IN_HISTORY_URL, headers=REQUEST_HEADERS)
            content = Selector(text=response.text)
            check_oops_page(content)
            res = solve_captcha(client, content, REQUEST_HEADERS)
            if res:
                response = client.get(
                    url=AMAZON_IN_HISTORY_URL, headers=REQUEST_HEADERS
                )
                content = Selector(text=response.text)

            turn_off_tracking(client, content, USER_AGENT)

            headers = {
                "anti-csrftoken-a2z": get_ajax_token(content=content),
                "user-agent": USER_AGENT,
            }

            response = client.get(
                url=AMAZON_CSRF_TOKEN_URL,
                headers=headers,
            )
            content = Selector(text=response.text)
            res = solve_captcha(client, content, REQUEST_HEADERS)
            if res:
                response = client.get(
                    url=AMAZON_CSRF_TOKEN_URL,
                    headers=headers,
                )
                content = Selector(text=response.text)

            headers = {
                "anti-csrftoken-a2z": get_token(content=content),
                "user-agent": USER_AGENT,
            }

            send_change_location_request(
                client=client,
                zip_code=zip_code,
                headers=headers,
            )
            # Verify that location changed correctly.
            response = client.get(
                url=AMAZON_IN_URL,
                headers=REQUEST_HEADERS,
            )
            content = Selector(text=response.text)
            res = solve_captcha(client, content, REQUEST_HEADERS)
            if res:
                response = client.get(
                    url=AMAZON_IN_URL,
                    headers=headers,
                )
                content = Selector(text=response.text)

            location_label = (
                content.css("span#glow-ingress-line2::text").get() or "Not Found"
            )

            assert zip_code in location_label
        except Exception as e:
            print(e)
            retry = True
            retry_count += 1
            continue

    if retry_count >= 10:
        print(f"Could not change the pincode to {zip_code}")
        print(USER_AGENT)
        raise TimeoutError(f"Could not change the pincode to {zip_code}")
