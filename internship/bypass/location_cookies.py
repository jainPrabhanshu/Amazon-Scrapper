import json

from curl_cffi import Session
from buybox.utils.counter import countdown_timer
from parsel import Selector

from bypass.captcha import check_oops_page, solve_captcha
from bypass.get_tokens import get_ajax_token, get_session_id, get_token
from settings.config import (AMAZON_ADDRESS_CHANGE_URL, AMAZON_CSRF_TOKEN_URL,
                             AMAZON_IN_HISTORY_URL, AMAZON_IN_URL)

max_retry = 2


def get_amazon_content(
    client: Session, start_url: str, REQUEST_HEADERS: dict
) -> str | None:
    retry = True
    count = 0
    response = ""
    while retry and count < max_retry:
        retry = False
        response = client.get(url=start_url)
        content = Selector(response.text)
        res = check_oops_page(content)
        if res:
            countdown_timer(10)
            retry = True
            count += 1
            continue
        res = solve_captcha(client, content, REQUEST_HEADERS)
        if res:
            countdown_timer(10)
            retry = True
            count += 1
            continue

    if count >= max_retry:
        return None
    return response.text if response != "" else ""


def turn_off_tracking(client: Session, content: Selector, USER_AGENT: str):
    acp_token = content.xpath(
        '//*[@id="end-of-filtered-list"]/parent::div/@data-acp-params'
    ).get()
    acp_data_path = content.xpath(
        '//*[@id="end-of-filtered-list"]/parent::div/@data-acp-path'
    ).get()
    acp_tracking = content.xpath(
        '//*[@id="end-of-filtered-list"]/parent::div/@data-acp-tracking'
    ).get()

    if acp_token is None or acp_data_path is None or acp_tracking is None:
        raise ConnectionError("Failed to turn off tracking")

    acp_headers = {
        "x-amz-acp-params": acp_token,
        "user-agent": USER_AGENT,
    }

    client.headers.update(acp_headers)

    res = client.post(
        f"https://www.amazon.in{acp_data_path}disableClickStreamTracking",
        params=json.loads(acp_tracking),
    )
    # print(res.text)

    assert res.status_code == 200, "Failed to turn off tracking"


def send_change_location_request(client: Session, zip_code: str, headers: dict):
    client.headers.update(headers)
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
    )
    assert response.json()["isValidAddress"], "Invalid change response"
    assert response.json()["successful"] == 1, "Invalid change response"


def get_session_cookies(
    client: Session, zip_code: str, USER_AGENT: str, REQUEST_HEADERS: dict
) -> bool:
    retry = True
    retry_count = 0
    while retry and retry_count < max_retry:
        retry = False
        try:
            response = client.get(url=AMAZON_IN_HISTORY_URL)
            content = Selector(text=response.text)
            check_oops_page(content)
            res = solve_captcha(client, content, REQUEST_HEADERS)
            if res:
                retry = True
                retry_count += 1
                continue

            turn_off_tracking(client, content, USER_AGENT)

            headers = {
                "anti-csrftoken-a2z": get_ajax_token(content=content),
                "user-agent": USER_AGENT,
            }

            client.headers.update(headers)
            response = client.get(
                url=AMAZON_CSRF_TOKEN_URL,
            )
            content = Selector(text=response.text)
            res = solve_captcha(client, content, REQUEST_HEADERS)
            if res:
                retry = True
                retry_count += 1
                continue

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
            # response = client.get(
            #     url=AMAZON_IN_URL,
            #     headers=REQUEST_HEADERS,
            # )
            # content = Selector(text=response.text)
            # res = solve_captcha(client, content, REQUEST_HEADERS)
            # if res:
            #     response = client.get(
            #         url=AMAZON_IN_URL,
            #         headers=headers,
            #     )
            #     content = Selector(text=response.text)
            #
            # location_label = (
            #     content.css("span#glow-ingress-line2::text").get() or "Not Found"
            # )
            #
            # assert zip_code in location_label
        except Exception as e:
            print(e)
            retry = True
            retry_count += 1
            continue

    if retry_count >= max_retry:
        print(f"Could not change the pincode to {zip_code}")
        return False

    return True
