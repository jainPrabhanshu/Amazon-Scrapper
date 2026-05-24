import os
from settings.config import APP_DIR

def remove_done(asins, result, pincodes):
    with open(os.path.join(APP_DIR,"buybox.txt"), "r") as f:
        done = eval(f.read())
    done_list = {pincode: [] for pincode in pincodes}
    for obj in done:
        done_list[obj["pincode"]].append(obj["asin"])

    for obj in done:
        result.put(obj)
    reduced_set = {}
    for pincode in pincodes:
        reduced_set[pincode] = [
            asin for asin in asins if asin not in done_list[pincode]
        ]
    return reduced_set
