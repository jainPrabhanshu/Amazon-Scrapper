import json
import os
import queue

from ranking_no_history.globals import volume_percent
from settings.config import APP_DIR


def add_search_vol(result: queue.Queue) -> queue.Queue:
    with open(os.path.join(APP_DIR, "keyword_volume.json"), "r") as f:
        mapping = json.loads(f.read())
    output = queue.Queue()
    for item in list(result.queue):
        keyword = item["keyword"]
        rank = int(item["rank"])
        scaling = float(volume_percent[str(item["pincode"])]) / 100

        rank_scaling = 0
        if rank <= 15:
            rank_scaling = 1
        elif rank <= 30:
            rank_scaling = 0.3
        elif rank <= 48:
            rank_scaling = 0.1
        elif rank <= 96:
            rank_scaling = 0.05

        if keyword in mapping:
            item["keyword_search_vol"] = mapping[keyword]
            item["picode_search_vol"] = mapping[keyword] * scaling
            item["search_vol"] = mapping[keyword] * scaling * rank_scaling
        else:
            item["keyword_search_vol"] = 0
            item["picode_search_vol"] = 0
            item["search_vol"] = 0

        output.put(item)

    return output
