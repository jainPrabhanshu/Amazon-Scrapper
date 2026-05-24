import queue
import random
import time
from datetime import datetime

from curl_cffi import Session
from parsel import Selector

from buybox.globals import cities, proxies_multi, proxies_single, states
from buybox.scrapper.get_info import get_info
from bypass.location_cookies import get_amazon_content, get_session_cookies
from settings.config import USER_AGENTS


def scrape(
    client: Session,
    pincode: str,
    asin: str,
    result: queue.Queue,
    REQUEST_HEADERS: dict,
):
    url = f"https://www.amazon.in/dp/{asin}"
    content = get_amazon_content(client, url, REQUEST_HEADERS)
    # other_sellers_url = f"https://www.amazon.in/gp/product/ajax/ref=dp_aod_NEW_mbc?asin={asin}&experienceId=aodAjaxMain"
    other_sellers_url = f"https://www.amazon.in/gp/product/ajax/aodAjaxMain?asin={asin}"
    other_seller_content = get_amazon_content(
        client, other_sellers_url, REQUEST_HEADERS
    )

    today = datetime.today().strftime("%A, %d %B").replace(" 0", " ")
    if content is None or other_seller_content is None:
        return
    soup = Selector(content)
    other_seller_soup = Selector(other_seller_content)
    info = get_info(soup, other_seller_soup)
    info["pincode"] = pincode
    info["asin"] = asin
    info["today"] = today
    info["city"] = cities[pincode]
    info["state"] = states[cities[pincode]]
    if info["parent_asin"] == "":
        info["parent_asin"] = asin
    result.put(info)


def multi_thread(
    pincode: str,
    proxy_type: str,
    result: queue.Queue,
    killed: queue.Queue,
    asins: dict,
    progress=None,
    task=None,
):
    if len(asins[pincode]) == 0:
        return
    print(f"Starting {pincode}")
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

    res = get_session_cookies(
        client, str(pincode), USER_AGENT=USER_AGENT, REQUEST_HEADERS=REQUEST_HEADERS
    )
    if not res:
        killed.put(pincode)
        print(f"Killing {pincode}")
        return
    for asin in asins[str(pincode)]:
        time.sleep(random.randint(2, 5))
        scrape(client, pincode, asin, result, REQUEST_HEADERS)
        if progress is not None:
            progress.advance(task, advance=1)
    print(f"Ending {pincode}")
