import copy
import json
import os
import queue

from ranking_no_history.google_sheets.get_data import (get_data, get_meta_data,
                                                       invert_data_entries,
                                                       sanitize_data)
from ranking_no_history.utils.parent_child_mapping import \
    make_child_parent_mapping
from ranking_no_history.utils.remove_done import remove_done
from settings.config import APP_DIR, buybox_meta_data, keyword_range

for file in ["ranking_no_history.txt", "ranking_no_history.txt.bak", "ranking_no_history_bogus.txt"]:
    path = os.path.join(APP_DIR, file)
    if not os.path.exists(path):
        with open(path, "w") as w:
            w.write("[]")
            w.flush()

make_child_parent_mapping()

_, pincodes, cities, states, volume_percent = get_meta_data(buybox_meta_data)

with open(os.path.join(APP_DIR, "parent_child_mapping.txt"), "r") as f:
    parent_child_mapping = eval(f.read())

readable_data = get_data(keyword_range)
sanitized_data, compitition_asins = sanitize_data(readable_data)
final_data = invert_data_entries(sanitized_data)

with open(os.path.join(APP_DIR, "final_data.txt"), "w") as w:
    w.write(json.dumps(final_data, indent=2))

final_data = dict(
    sorted(final_data.items(), key=lambda item: len(item[1]), reverse=True)
)

def setup_queues(pincodes):
    print("Setting up queues")
    result = queue.Queue()
    killed = queue.Queue()
    keywords = list(final_data.keys())
    work = {pincode: copy.deepcopy(final_data) for pincode in pincodes}

    download_new_report = not remove_done(pincodes, work, result)
    return result, killed, keywords, work, download_new_report

# item_per_pincode = int(max_items / len(pincodes))
#
# for pincode in pincodes:
#     if item_per_pincode < len(work[pincode]):
#         work[pincode] = {
#             k: work[pincode][k] for k in list(work[pincode].keys())[:item_per_pincode]
#         }

total_items = 0
for keyword in final_data.keys():
    total_items += len(final_data[keyword])
    for parent in final_data[keyword]:
        total_items += len(compitition_asins[parent])
total_items *= len(pincodes) + 2

print(f"Total items = {total_items}")

proxies_single = {
    pincode: f"http://localhost:{9080 + i}" for i, pincode in enumerate(pincodes)
}
proxies_multi = {
    pincode: f"http://localhost:{8180 + i}" for i, pincode in enumerate(pincodes)
}
