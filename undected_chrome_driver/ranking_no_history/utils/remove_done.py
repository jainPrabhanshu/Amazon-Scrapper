import queue
from ranking_no_history.config import pincodes


def remove_done(work: dict[str, dict[str, list]], result: queue.Queue):
    with open("ranking_no_history.txt", "r") as f:
        done = eval(f.read())

    for item in done:
        if item["keyword"] in work[item["pincode"]]:
            if item["parent_asin"] in work[item["pincode"]][item["keyword"]]:
                work[item["pincode"]][item["keyword"]].remove(item["parent_asin"])
        result.put(item)

    for pincode in pincodes:
        keywords = list(work[pincode].keys())
        for keyword in keywords:
            if len(work[pincode][keyword]) == 0:
                work[pincode].pop(keyword)
