import csv
import json
import os
from shutil import copyfile
from datetime import datetime

from google.write_data import update_values
from ranking_no_history.globals import total_items
from settings.config import (APP_DIR, ranking_data_range,
                             ranking_write_data_sheet_id)


def write_data(range):
    main_file = os.path.join(APP_DIR, "ranking_no_history_bogus.txt")
    with open(main_file, "r") as f:
        result = eval(f.read().replace("false", "False").replace("true", "True"))

    header = [
        "pincode",
        "city",
        "state",
        "competitor_entry",
        "keyword",
        "parent_asin",
        "asin",
        "rank",
        "sold",
        "price",
        "normal_delivery",
        "fastest_delivery",
        "ltd",
        "norm0",
        "fast0",
        "norm1",
        "fast1",
        "norm2",
        "fast2",
        "norm3",
        "fast3",
        "norm4",
        "fast4",
        "tod",
        "tod1",
        "tod2",
        "tod3",
        "tod4",
        "tod5",
        "min tod",
        "keyword_search_vol",
        "picode_search_vol",
        "search_vol",
        "total tod",
    ]
    values = [
        [
            "Pincode",
            "City",
            "State",
            "Competitor Entry",
            "Keyword",
            "Parent ASIN",
            "ASIN",
            "Rank",
            "Sold",
            "Price",
            "Normal Delivery",
            "Fastest Delivery",
            "Limited time deal",
            "Item 1 Normal Delivery",
            "Item 1 Fastest Delivery",
            "Item 2 Normal Delivery",
            "Item 2 Fastest Delivery",
            "Item 3 Normal Delivery",
            "Item 3 Fastest Delivery",
            "Item 4 Normal Delivery",
            "Item 4 Fastest Delivery",
            "Item 5 Normal Delivery",
            "Item 5 Fastest Delivery",
            "Time to Deliver",
            "Item 1 Time to Deliver",
            "Item 2 Time to Deliver",
            "Item 3 Time to Deliver",
            "Item 4 Time to Deliver",
            "Item 5 Time to Deliver",
            "Minimum Time to Deliver",
            "Total Keyword Search Volume",
            "Pincode-Keyword Search Volume",
            "Search Volume",
            "Difference of TOD",
        ]
    ]

    for item in result:
        v = []
        for head in header:
            v.append(item[head])
        values.append(v)

    update_values(
        range_name=range,
        values=values,
        write_sheet_id=ranking_write_data_sheet_id,
        shift_old=False,
    )

    copyfile(main_file, os.path.join(APP_DIR, f"ranking_{str(datetime.now().date()).replace("-", "_")}.txt"))
    write_to_csv(main_file, os.path.join(APP_DIR, f"ranking_{str(datetime.now().date()).replace("-", "_")}.csv"))

    if len(result) >= total_items:
        with open(os.path.join(APP_DIR, "ranking_no_history.txt"), "w") as w:
            w.write("[]")
    else:
        print("All items not done yet")


def write_to_csv(json_file, csv_file):
    # Open the JSON file
    with open(os.path.join(APP_DIR, json_file), "r", encoding="utf-8") as f:
        data = json.load(f)

    # Check if the data is a list
    if not isinstance(data, list):
        raise ValueError("JSON data should be a list of dictionaries.")

    # Open the CSV file for writing
    with open(os.path.join(APP_DIR, csv_file), "w", newline="", encoding="utf-8") as f:
        # Create CSV writer
        writer = csv.DictWriter(f, fieldnames=data[0].keys())

        # Write header
        writer.writeheader()

        # Write data rows
        for row in data:
            writer.writerow(row)


if __name__ == "__main__":
    write_data(ranking_data_range)
