import json
import csv
import os

from settings.config import APP_DIR

def json_to_csv(json_file, csv_file):
    # Open the JSON file
    with open(os.path.join(APP_DIR, json_file), 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Check if the data is a list
    if not isinstance(data, list):
        raise ValueError("JSON data should be a list of dictionaries.")

    # Open the CSV file for writing
    with open(os.path.join(APP_DIR, csv_file), 'w', newline='', encoding='utf-8') as f:
        # Create CSV writer
        writer = csv.DictWriter(f, fieldnames=data[0].keys())

        # Write header
        writer.writeheader()

        # Write data rows
        for row in data:
            writer.writerow(row)

    print(f"Converted {json_file} to {csv_file} successfully.")


# Example usage:
json_to_csv('ranking_no_history.txt', 'output.csv')
