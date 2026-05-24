from ranking_no_history.utils.parent_child_mapping import make_child_parent_mapping
import copy
from ranking_no_history.config import base_url, max_items
from ranking_no_history.google_sheets.get_data import (
    get_data,
    sanitize_data,
    invert_data_entries,
)
from ranking_no_history.config import pincodes
import json
import queue
from ranking_no_history.utils.remove_done import remove_done
import undetected_chromedriver as uc

# make_child_parent_mapping()

with open("parent_child_mapping.txt", "r") as f:
    parent_child_mapping = eval(f.read())

with open("final_data.txt", "r") as f:
    final_data = eval(f.read())

# url = f"{base_url}?sheet=Parent-keyword"
# readable_data = get_data(url)
# sanitized_data = sanitize_data(readable_data)
# final_data = invert_data_entries(sanitized_data)
#
# with open("final_data.txt", "w") as w:
#     w.write(json.dumps(final_data, indent=2))

# final_data = {k: final_data[k] for k in list(final_data)[:100]}
# print(json.dumps(final_data, indent=2))

result = queue.Queue()
keywords = list(final_data.keys())
work = {pincode: copy.deepcopy(final_data) for pincode in pincodes}
remove_done(work, result)

item_per_pincode = max_items/len(pincodes)

for pincode in pincodes:
    items = 0
    index = -1
    for i, keyword in enumerate(keywords):
        if keyword in work[pincode]:
            items += len(work[pincode][keyword])
            if items >= item_per_pincode:
                index = i
                break
    if index != -1:
        work[pincode] = {k: work[pincode][k] for k in list(work[pincode].keys())[:index]}

# mapable_data = mapable_tuples(keywords, pincodes)
# print(len(mapable_data))
# remove_done(mapable_data, final_data, result)
# print(len(mapable_data))

total_items = 0
for keyword in final_data.keys():
    total_items += len(final_data[keyword])
print(total_items)
total_items *= len(pincodes)

drivers = {}

for pincode in pincodes:
    options = uc.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument(f"--user-data-dir=/tmp/uc_profile_{pincode}")
    new_instance = uc.Chrome(options=options, use_subprocess=True, keep_alive=True)
    drivers[pincode] = new_instance
    print(f"Driver for {pincode} done~")

print(f"Total items = {total_items}")
