import random
import json
import time

import httpx
from ranking_no_history.globals import result, work, drivers
from ranking_no_history.config import USER_AGENTS, max_pages, proxies
from ranking_no_history.scrapper.location_cookies import (
    get_amazon_content,
    get_session_cookies,
)
from ranking_no_history.scrapper.parse_one_page import parse_one_page


def scrape_item(pincode: str):
    if len(work[pincode]) == 0:
        return

    # USER_AGENT = USER_AGENTS[random.randint(0, len(USER_AGENTS) - 1)]
    # proxy = proxies[pincode]
    # client = httpx.Client(proxy=proxy, headers=REQUEST_HEADERS, timeout=20)
    driver = drivers[pincode]
    driver.get("https://www.amazon.in")
    # driver.get("https://www.amazon.in/gp/history")

    cookies = driver.get_cookies()

    cookie_jar = {cookie["name"]: cookie["value"] for cookie in cookies}
    USER_AGENT = driver.execute_script("return navigator.userAgent;")
    REQUEST_HEADERS = {"Accept-Language": "en", "User-Agent": USER_AGENT}

    client = httpx.Client(cookies=cookie_jar, timeout=20)

    driver.quit()

    print(json.dumps(cookie_jar, indent=2))
    print(f"Done with chrome browser on {pincode}")

    get_session_cookies(
        client, str(pincode), USER_AGENT=USER_AGENT, REQUEST_HEADERS=REQUEST_HEADERS
    )

    for keyword in work[pincode]:
        found = [False for _ in work[pincode][keyword]]
        for page in range(1, max_pages + 1):
            url = "https://www.amazon.in/s?k=" + keyword + "&page=" + str(page)
            page_source = get_amazon_content(
                client, url, REQUEST_HEADERS=REQUEST_HEADERS
            )
            if page_source is None:
                print("Load error")
                break
            objs = parse_one_page(page_source, keyword, page, pincode, found)
            for obj in objs:
                result.put(obj)
        for i, nf in enumerate(found):
            if not nf:
                obj = {
                    "pincode": pincode,
                    "keyword": keyword,
                    "asin": "-",
                    "parent_asin": work[pincode][keyword][i],
                    "rank": "999",
                    "sold": "",
                    "price": "",
                    "normal_delivery": "",
                    "fastest_delivery": "",
                }
                result.put(obj)
