from ranking.utils.parent_child_mapping import make_child_parent_mapping
import os

from ranking.google_sheets.get_data import get_data, sanitize_data, invert_data_entries
from settings.config import (
    keyword_range,
    max_items,
    parent_child_mapping_range,
    APP_DIR,
)
from ranking.utils.remove_done import remove_done
import json
import queue
from ranking.utils.mappable_tuples import mapable_tuples

make_child_parent_mapping(parent_child_mapping_range)

with open(os.path.join(APP_DIR,"parent_child_mapping.txt"), "r") as f:
    parent_child_mapping = eval(f.read())

# with open("final_data.txt", "r") as f:
#     final_data = eval(f.read())

readable_data = get_data(keyword_range)
sanitized_data = sanitize_data(readable_data)
final_data = invert_data_entries(sanitized_data)

with open(os.path.join(APP_DIR,"final_data.txt"), "w") as w:
    w.write(json.dumps(final_data, indent=2))

# final_data = {k: final_data[k] for k in list(final_data)[:100]}
# print(json.dumps(final_data, indent=2))

result = queue.Queue()
keywords = list(final_data.keys())
mapable_data = mapable_tuples(keywords, pincodes)
print("Total mapping:", len(mapable_data))
remove_done(mapable_data, final_data, result)
print("Todo mapping:", len(mapable_data))
mapable_data = mapable_data[:max_items]
print("Current mapping:", len(mapable_data))

total_items = 0
for key in final_data:
    total_items += len(final_data[key])

total_items *= len(pincodes)
print(f"Total items = {total_items}")
print(f"Done items = {len(list(result.queue))}")
