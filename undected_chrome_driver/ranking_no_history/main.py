import json
import concurrent.futures
from ranking_no_history.globals import result, keywords, work
from ranking_no_history.config import base_url, pincodes
from ranking_no_history.google_sheets.write_data import write_data
from ranking_no_history.scrapper.scrapper import scrape_item

# %%

print("Number of results computed -", len(list(result.queue)))
print("Number of total keywords -", len(keywords))
for pincode in pincodes:
    print(f"{pincode} - {len(work[pincode])}")

# %%

try:
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(pincodes)) as executor:
        executor.map(scrape_item, pincodes)
except Exception as e:
    print(e)
finally:
    with open("ranking_no_history.txt", "w") as f:
        f.write(json.dumps(list(result.queue), indent=2))

# %%

# try:
#     for pincode in pincodes:
#         scrape_item(pincode)
# except Exception as e:
#     print(e)
# finally:
#     with open("ranking_no_history.txt", "w") as f:
#         f.write(json.dumps(list(result.queue), indent=2))

# %%

print("Number of results computed -", len(list(result.queue)))

# %%

write_data(base_url)
