import json
import os

from google.get_data import get_values
from settings.config import APP_DIR, mizorum_pincode, tripura_pincode


def get_data(range):
    raw_data = get_values(range)
    if raw_data is not None:
        readable_data = raw_data["values"]
        return readable_data


def sanitize_data(data):
    headers = data[0]
    asin_index = headers.index("Parent ASIN")
    compitition_asins = {}
    compitition_index = 0
    sanitized_data = {}
    for item in data[1:]:
        if len(item) > asin_index:
            if len(item[compitition_index]) == 0:
                compitition_asins[item[asin_index]] = []
            else:
                compi_asins = item[compitition_index].split(",")
                compitition_asins[item[asin_index]] = compi_asins

        current_entry = []
        put_entry = False
        seen_once = False
        for i, entry in enumerate(item):
            if (
                len(headers) > i and headers[i].lower().startswith("keyword")
            ) or seen_once:
                seen_once = True
                if entry != "" and isinstance(entry, str):
                    put_entry = True
                    current_entry.append(entry)
        if put_entry:
            sanitized_data[item[asin_index]] = current_entry
    return sanitized_data, compitition_asins


def invert_data_entries(sanitized_data):
    final_data = {}
    for key in sanitized_data:
        for keyword in sanitized_data[key]:
            if keyword in final_data:
                final_data[keyword].append(key)
            else:
                final_data[keyword] = []
                final_data[keyword].append(key)
    return final_data


def get_meta_data(range):
    data = get_values(range)
    if data is not None:
        data = data["values"]
        asins = set()
        pincodes = set()
        cities = {}
        states = {}
        volume_percent = {}
        asin_index = 0
        pincode_index = 1
        city_index = 2
        state_index = 3
        volume_index = 4
        headers = data[0]
        for i, header in enumerate(headers):
            if "asin" in header.lower():
                asin_index = i
            elif "pin" in header.lower():
                pincode_index = i
            elif "city" in header.lower():
                city_index = i
            elif "state" in header.lower():
                state_index = i
            elif "volume" in header.lower():
                volume_index = i
        for row in data[1:]:
            if len(row) >= asin_index + 1:
                asins.add(str(row[asin_index]))
            if len(row) >= pincode_index + 1:
                pincodes.add(str(row[pincode_index]))
            if len(row) >= city_index + 1:
                cities[str(row[pincode_index])] = row[city_index]
            if len(row) >= state_index + 1:
                states[row[city_index]] = row[state_index]
            if len(row) >= volume_index + 1:
                volume_percent[str(row[pincode_index])] = row[volume_index]
        volume_percent[str(mizorum_pincode)] = 0
        volume_percent[str(tripura_pincode)] = 0
        if "" in asins:
            asins.remove("")
        if "" in pincodes:
            pincodes.remove("")
        return list(asins), list(pincodes), cities, states, volume_percent
    else:
        raise ValueError("Couldn't get data")


if __name__ == "__main__":
    readable_data = get_data("Parent-keyword")
    sanitized_data = sanitize_data(readable_data)
    final_data = invert_data_entries(sanitized_data)

    with open(os.path.join(APP_DIR, "final_data.txt"), "w") as w:
        w.write(json.dumps(final_data, indent=2))
