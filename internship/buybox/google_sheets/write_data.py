import os
from datetime import datetime

from buybox.globals import total_items
from buybox.utils.all_products_delivery import main as write_seller_info
from google.write_data import update_values
from settings.config import APP_DIR, buybox_range


def write_data(range: str):
    with open(os.path.join(APP_DIR, "buybox_bogus.txt"), "r") as f:
        result = eval(f.read())

    header = [
        "pincode",
        "city",
        "state",
        "parent_asin",
        "asin",
        "price",
        "seller",
        "fullfilment",
        "normal_delivery",
        "fastest_delivery",
        "today",
        "stars",
        "star5",
        "star4",
        "star3",
        "star2",
        "star1",
        "total_ratings",
        "best_seller1",
        "best_seller2",
        "best_seller3",
        "limited_time_deal",
        "learn_more_tags",
        "breadcrums",
        "num_other_sellers",
        "other_sellers",
    ]
    values = [
        [
            "Pincode",
            "City",
            "State",
            "Parent ASIN",
            "ASIN",
            "Price",
            "Seller",
            "Fullfilment",
            "Normal Delivery",
            "Fastest Delivery",
            "Today",
            "Stars",
            "5 Stars %",
            "4 Stars %",
            "3 Stars %",
            "2 Stars %",
            "1 Stars %",
            "Total Ratings",
            "Best Seller 1",
            "Best Seller 2",
            "Best Seller 3",
            "Limited time deal",
            "Learn more",
            "Breadcrums",
            "Number of other sellers",
            "Other sellers",
        ]
    ]



    if len(result) >= total_items:
        for item in result:
            v = []
            for head in header:
                v.append(item[head])
            values.append(v)

        write_seller_info(values)
        update_values(range, values, shift_old=False, use_service_account=True)

        with open(os.path.join(APP_DIR, "buybox.txt"), "r") as f:
            with open(
                os.path.join(
                    APP_DIR,
                    f"buybox{str(datetime.now().date()).replace('-', '_')}.txt.bak",
                ),
                "w",
            ) as w:
                w.write(f.read())
        with open(os.path.join(APP_DIR, "buybox.txt"), "w") as w:
            w.write("[]")
    else:
        print("All work not done yet")


if __name__ == "__main__":
    write_data(buybox_range)
