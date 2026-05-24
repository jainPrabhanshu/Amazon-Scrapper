import json
import os
import httpx
from parsel import Selector

from settings.config import APP_DIR

base_url = "https://script.google.com/macros/s/AKfycbyB4COdH85cs_01ZjcYOLrwGSaqaYIrV8N5KPD4BxNq7tKDPA1Bq3bgfF5s7F6bjBZ2/exec"
data = httpx.get(f"{base_url}?sheet=Amazon", follow_redirects=True)

def get_parent_asin(selector: Selector) -> str | None:
    parent_asin_link = selector.css("div#twister_feature_div a::attr(href)").get()
    if parent_asin_link is not None:
        parent_asin = (parent_asin_link.split("twister_")[1]).split("?")[0]
    else:
        parent_asin = None

    return parent_asin


def parse_data(content: str):
    output = {}
    asin_index = 4
    data = eval(content)
    headers = data[1]
    for i,header in enumerate(headers):
        if header == "ASIN":
            asin_index = i


    asins = []
    for row in data[2:]:
        asins.append(row[asin_index])

    for asin in asins:
        res = httpx.get(f"https://www.amazon.in/dp/{asin}")
        parent_asin = get_parent_asin(Selector(res.text)) or asin
        if parent_asin in output:
            output[parent_asin].append(asin)
        else:
            output[parent_asin] = []
            output[parent_asin].append(asin)

    with open(os.path.join(APP_DIR,"new_parent_child_mapping.txt"), "w") as w:
        w.write(json.dumps(output, indent=2))

if __name__ == "__main__":
    parse_data(data.text)

