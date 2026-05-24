import queue

from buybox.google_sheets.get_data import get_meta_data
from buybox.utils.remove_done import remove_done
from settings.config import buybox_meta_data, APP_DIR
import os

for file in ["buybox.txt", "buybox.txt.bak", "buybox_bogus.txt"]:
    path = os.path.join(APP_DIR, file)
    if not os.path.exists(path):
        with open(path, "w") as w:
            w.write("[]")
            w.flush()


asins_, pincodes, cities, states = get_meta_data(buybox_meta_data)
total_items = len(asins_) * (len(pincodes) + 2)
print(f"{len(asins_)} asins")
print(f"{len(pincodes)} pincodes")

def setup_queues(asins_, pincodes):
    result = queue.Queue()
    killed = queue.Queue()
    asins = remove_done(asins_, result, pincodes)
    return result, killed, asins

# max_limit = int(max_items / len(pincodes))
# max_limit = 10000
# asins = {pincode: asins__[pincode][:max_limit] for pincode in pincodes}

proxies_single = {
    pincode: f"http://localhost:{9080 + i}" for i, pincode in enumerate(pincodes)
}
proxies_multi = {
    pincode: f"http://localhost:{8180 + i}" for i, pincode in enumerate(pincodes)
}
