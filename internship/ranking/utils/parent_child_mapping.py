import json
import os

from google.get_data import get_values
from settings.config import APP_DIR


def make_child_parent_mapping(range):
    data = get_values(range)
    if data is not None:
        data = data["values"]
        parent_index = data[0].index("Parent ASIN")
        child_index = data[0].index("ASIN")
        parent_asins = [item[parent_index] for item in data[1:]]
        child_asins = [item[child_index] for item in data[1:]]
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

        with open(os.path.join(APP_DIR, "parent_child_mapping.txt"), "w") as w:
            w.write(json.dumps(mapping, indent=2))
    else:
        raise ValueError("Couldnt get parent child mapping")
