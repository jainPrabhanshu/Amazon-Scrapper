from bs4 import BeautifulSoup
import httplib2
from lxml import etree
import requests

http = httplib2.Http()
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}
cookies = {
    "delivery_postal_code": "160047"  # Change this to your required PIN code
}
def main():
    response = requests.get("https://amazon.in",headers=headers,cookies=cookies)
    soup = BeautifulSoup(response.text, "html.parser")
    tree = etree.HTML(str(soup))
    print(tree.xpath('//*[@id="glow-ingress-line1"]')[0].text)
    # print(soup.prettify())


if __name__ == "__main__":
    main()
