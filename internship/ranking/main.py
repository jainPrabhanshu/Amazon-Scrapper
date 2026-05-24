import json
import os
import concurrent.futures
from ranking.globals import mapable_data, result, total_items
from settings.config import ranking_data_range, APP_DIR
from ranking.google_sheets.write_data import write_data
from ranking.scrapper.scrapper import scrape_item

# %%

with open(os.path.join(APP_DIR, "ranking.txt"), "r") as f:
    data = f.read()
    with open(os.path.join(APP_DIR,"ranking.txt.bak"), "w") as w:
        w.write(data)

# %%

print("Number of results computed -", len(list(result.queue)))
print("Number of results to be computed -", total_items)

# %%

try:
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        executor.map(lambda p: scrape_item(*p), mapable_data)
except Exception as e:
    print(e)
finally:
    with open(os.path.join(APP_DIR,"ranking.txt"), "w") as f:
        f.write(json.dumps(list(result.queue), indent=2))

# %%

# try:
#     for pincode, keyword in mapable_data:
#         scrape_item(pincode, keyword)
# except Exception as e:
#     print(e)
# finally:
#     with open("ranking.txt", "w") as f:
#         f.write(json.dumps(list(result.queue), indent=2))

# %%

print("Number of results computed -", len(list(result.queue)))

# %%

write_data(ranking_data_range)
