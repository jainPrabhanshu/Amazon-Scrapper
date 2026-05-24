import queue
import random
import time
from datetime import datetime

from curl_cffi import Session

from bypass.location_cookies import get_amazon_content, get_session_cookies
from ranking_no_history.globals import (cities, compitition_asins,
                                        proxies_multi, proxies_single, states)
from ranking_no_history.scrapper.parse_one_page import parse_one_page
from settings.config import USER_AGENTS, max_pages


def scrape_item(
    pincode: str,
    result: queue.Queue,
    killed: queue.Queue,
    work: dict,
    proxy_type="None",
    progress=None,
    task=None,
):
    if len(work[pincode]) == 0:
        return
    USER_AGENT = USER_AGENTS[random.randint(0, len(USER_AGENTS) - 1)]
    REQUEST_HEADERS = {"Accept-Language": "en", "User-Agent": USER_AGENT}
    if proxy_type == "None":
        client = Session(impersonate="firefox")
    elif proxy_type == "Single":
        proxy = proxies_single[pincode]
        client = Session(impersonate="firefox", proxy=proxy)
    elif proxy_type == "Multi":
        proxy = proxies_multi[pincode]
        client = Session(impersonate="firefox", proxy=proxy)
    else:
        client = Session(impersonate="firefox")

    succ = get_session_cookies(
        client, str(pincode), USER_AGENT=USER_AGENT, REQUEST_HEADERS=REQUEST_HEADERS
    )

    if not succ:
        killed.put(pincode)
        print(f"Killing {pincode}")
        return

    today = str(datetime.now().date())

    for keyword in work[pincode]:
        time.sleep(random.random())
        found = [False for _ in work[pincode][keyword]]
        compi_found = {
            parent: [False for _ in compitition_asins[parent]]
            for parent in work[pincode][keyword]
        }
        extra_info = {
            "norm0": "",
            "fast0": "",
            "norm1": "",
            "fast1": "",
            "norm2": "",
            "fast2": "",
            "norm3": "",
            "fast3": "",
            "norm4": "",
            "fast4": "",
            "today": today,
            "pincode": pincode,
            "city": cities[pincode],
            "state": states[cities[pincode]],
        }
        for page in range(1, max_pages + 1):
            url = "https://www.amazon.in/s?k=" + keyword + "&page=" + str(page)
            page_source = get_amazon_content(
                client, url, REQUEST_HEADERS=REQUEST_HEADERS
            )
            if page_source is None:
                print(f"Killing thread for {pincode}")
                return
            objs, extra = parse_one_page(
                page_source, work, keyword, page, pincode, found, compi_found
            )
            extra_info.update(extra)
            for obj in objs:
                obj.update(extra_info)
                result.put(obj)
        for i, nf in enumerate(found):
            if not nf:
                obj = {
                    "pincode": pincode,
                    "keyword": keyword,
                    "asin": "-",
                    "parent_asin": work[pincode][keyword][i],
                    "competitor_entry": False,
                    "rank": 128,
                    "sold": "",
                    "price": "",
                    "normal_delivery": "",
                    "fastest_delivery": "",
                    "ltd": "",
                }
                obj.update(extra_info)
                result.put(obj)
        for parent in compi_found:
            for i, nf in enumerate(compi_found[parent]):
                if not nf:
                    obj = {
                        "pincode": pincode,
                        "keyword": keyword,
                        "asin": compitition_asins[parent][i],
                        "parent_asin": parent,
                        "competitor_entry": True,
                        "rank": 128,
                        "sold": "",
                        "price": "",
                        "normal_delivery": "",
                        "fastest_delivery": "",
                        "ltd": "",
                    }
                    obj.update(extra_info)
                    result.put(obj)
        if progress is not None:
            progress.advance(task, advance=1)
