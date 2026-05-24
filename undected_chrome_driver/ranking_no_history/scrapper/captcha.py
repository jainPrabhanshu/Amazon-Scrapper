import httpx
from parsel import Selector


def solve_captcha(
    client: httpx.Client, selector: Selector, REQUEST_HEADERS: dict
) -> bool:
    text = selector.css("div.a-box-inner h4::text").get() or ""
    if "Click the button below to continue shopping" not in text:
        return False

    print("Trying to solve captcha")

    value1 = selector.css('input[name="amzn"]::attr(value)')
    value2 = selector.css('input[name="field-keywords"]::attr(value)')
    url = f"https://www.amazon.in/errors/validateCaptcha?amzn={value1}&field-keywords={value2}"
    response = client.get(url, headers=REQUEST_HEADERS)
    print(response.status_code)
    if response.status_code == 200:
        print("Solved captcha")
        response = client.get("https://www.amazon.in", headers=REQUEST_HEADERS)
    return True


def check_oops_page(selector: Selector) -> bool:
    b = selector.css("html body center p font font b::text").get() or ""
    if "oops" in b.lower():
        print("Oops!")
        return True
    return False
