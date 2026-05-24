import json

import os
from settings.config import APP_DIR
from google.get_data import get_values


def make_child_parent_mapping():
    data = get_values("Amazon")
    if data is not None:
        data = data["values"]
        parent_index = data[0].index("Parent ASIN")
        child_index = data[0].index("ASIN")
        parent_asins = [item[parent_index] for item in data[1:] if len(item) > child_index]
        child_asins = [item[child_index] for item in data[1:] if len(item) > child_index]
        mapping = {}
        for i, parent_asin in enumerate(parent_asins):
            if parent_asin == "":
                parent_asin = child_asins[i]
            if parent_asin in mapping:
                mapping[parent_asin].append(child_asins[i])
            else:
                mapping[parent_asin] = []
                mapping[parent_asin].append(child_asins[i])

        with open(os.path.join(APP_DIR,"parent_child_mapping.txt"), "w") as w:
            w.write(json.dumps(mapping, indent=2))

if __name__ == "__main__":
    make_child_parent_mapping()
