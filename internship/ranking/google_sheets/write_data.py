import os
from google.write_data import update_values
from settings.config import APP_DIR
from ranking.globals import total_items


def write_data(range):
    with open(os.path.join(APP_DIR,"ranking.txt"), "r") as f:
        result = eval(f.read())

    header = [
        "pincode",
        "keyword",
        "parent_asin",
        "asin",
        "rank",
        "sold",
        "price",
        "normal_delivery",
        "fastest_delivery",
        "ltd",
    ]
    values = [
        [
            "Pincode",
            "Keyword",
            "Parent ASIN",
            "ASIN",
            "Rank",
            "Sold",
            "Price",
            "Normal Delivery",
            "Fastest Delivery",
            "Limited time deal",
        ]
    ]

    for item in result:
        v = []
        for head in header:
            v.append(item[head])
        values.append(v)

    update_values(range, values)

    if len(result) == total_items:
        with open(os.path.join(APP_DIR,"ranking.txt"), "w") as w:
            w.write("[]")
    else:
        print("All items not done yet")
