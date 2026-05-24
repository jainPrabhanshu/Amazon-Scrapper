import os
import queue

from settings.config import APP_DIR


def remove_done(
    pincodes: list, work: dict[str, dict[str, list]], result: queue.Queue
) -> bool:
    removed_anything = False

    with open(os.path.join(APP_DIR, "ranking_no_history.txt"), "r") as f:
        done = eval(f.read().replace("false", "False").replace("true", "True"))

    for item in done:
        if item["keyword"] in work[item["pincode"]]:
            if item["parent_asin"] in work[item["pincode"]][item["keyword"]]:
                work[item["pincode"]][item["keyword"]].remove(item["parent_asin"])
        result.put(item)

    if len(list(result.queue)) > 0:
        removed_anything = True

    for pincode in pincodes:
        keywords = list(work[pincode].keys())
        for keyword in keywords:
            if len(work[pincode][keyword]) == 0:
                work[pincode].pop(keyword)

    return removed_anything
