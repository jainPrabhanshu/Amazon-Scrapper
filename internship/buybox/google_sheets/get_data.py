from google.get_data import get_values


def get_asins(range):
    """Get the data from the main Amazon sheet"""
    data = get_values(range, use_service_account=True)
    if data is not None:
        data = data["values"]
        asins = set()

        headers = data[0]
        asin_index = 4
        for i, header in enumerate(headers):
            if header == "ASIN":
                asin_index = i
                break

        for row in data[1:]:
            asins.add(row[asin_index])

        return asins
    else:
        return None


def get_meta_data(range):
    data = get_values(range, use_service_account=True)
    if data is not None:
        data = data["values"]
        asins = set()
        pincodes = set()
        cities = {}
        states = {}
        asin_index = 0
        pincode_index = 1
        city_index = 2
        state_index = 3
        headers = data[0]
        for i, header in enumerate(headers):
            if "asin" in header.lower():
                asin_index = i
            elif "pincode" in header.lower():
                pincode_index = i
            elif "city" in header.lower():
                city_index = i
            elif "state" in header.lower():
                state_index = i
        for row in data[1:]:
            if len(row) >= asin_index + 1:
                asins.add(str(row[asin_index]))
            if len(row) >= pincode_index + 1:
                pincodes.add(str(row[pincode_index]))
            if len(row) >= city_index + 1:
                cities[str(row[pincode_index])] = row[city_index]
            if len(row) >= state_index + 1:
                states[row[city_index]] = row[state_index]
        if "" in asins:
            asins.remove("")
        if "" in pincodes:
            pincodes.remove("")
        return list(asins), list(pincodes), cities, states
    else:
        raise ValueError("Couldn't get data")
