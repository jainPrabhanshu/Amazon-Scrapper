import httpx
import json
from ranking_no_history.config import base_url


def make_child_parent_mapping():
    data = httpx.get(f"{base_url}?sheet=Amazon", follow_redirects=True)
    data = eval(data.text)
    parent_index = data[1].index("Parent ASIN")
    child_index = data[1].index("ASIN")
    parent_asins = [item[parent_index] for item in data[2:]]
    child_asins = [item[child_index] for item in data[2:]]
    mapping = {}
    for i, parent_asin in enumerate(parent_asins):
        if parent_asin == "":
            mapping[child_asins[i]] = [child_asins[i]]
            continue
        if parent_asin in mapping:
            mapping[parent_asin].append(child_asins[i])
        else:
            mapping[parent_asin] = []
            mapping[parent_asin].append(child_asins[i])

    with open("parent_child_mapping.txt", "w") as w:
        w.write(json.dumps(mapping, indent=2))
