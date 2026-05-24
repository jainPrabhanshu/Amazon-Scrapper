from google.get_data import get_values
import json


def get_data(range):
    raw_data = get_values(range)
    if raw_data is not None:
        readable_data = raw_data["values"]
        return readable_data


def sanitize_data(data):
    headers = data[0]
    asin_index = headers.index("Parent ASIN")
    sanitized_data = {}
    for item in data[1:]:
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
    return sanitized_data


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


if __name__ == "__main__":
    readable_data = get_data("Parent-keyword")
    sanitized_data = sanitize_data(readable_data)
    final_data = invert_data_entries(sanitized_data)

    with open("final_data.txt", "w") as w:
        w.write(json.dumps(final_data, indent=2))
