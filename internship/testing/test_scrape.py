import random

import httpx
from ranking_no_history.globals import final_data, result, keywords
from ranking_no_history.config import USER_AGENTS, max_pages
from ranking_no_history.scrapper.location_cookies import (
    get_amazon_content,
    get_session_cookies,
)
from ranking_no_history.scrapper.parse_one_page import parse_one_page


def scrape_item(pincode: str):
    USER_AGENT = USER_AGENTS[random.randint(0, len(USER_AGENTS) - 1)]
    REQUEST_HEADERS = {"Accept-Language": "en", "User-Agent": USER_AGENT}
    client = httpx.Client()
    get_session_cookies(
        client, str(pincode), USER_AGENT=USER_AGENT, REQUEST_HEADERS=REQUEST_HEADERS
    )

    for keyword in keywords:
        found = [False for _ in final_data[keyword]]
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
                    "parent_asin": final_data[keyword][i],
                    "rank": 128,
                    "sold": "",
                    "price": "",
                    "normal_delivery": "",
                    "fastest_delivery": "",
                }
                result.put(obj)

#%%

scrape_item("160047")
