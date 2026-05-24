import json
import os
import time

from rich.progress import (BarColumn, Progress, TextColumn, TimeElapsedColumn,
                           TimeRemainingColumn)

from buybox.globals import asins_, pincodes, setup_queues, total_items
from buybox.google_sheets.write_data import write_data
from buybox.scrapper.scarpper import multi_thread
from buybox.utils.add_bogus import add_bogus_values
from buybox.utils.counter import countdown_timer
from settings.config import APP_DIR, buybox_range

# %%


def scrape_once(proxy_type: str):
    result, killed, asins = setup_queues(asins_, pincodes)
    with open(os.path.join(APP_DIR, "buybox.txt"), "r") as f:
        with open(os.path.join(APP_DIR, "buybox.txt.bak"), "w") as w:
            w.write(f.read())

    # %%

    prev = len(list(result.queue))

    # %%

    print(json.dumps(asins, indent=2))

    # %%

    do_to_pincodes = [pincode for pincode in pincodes if len(asins[pincode]) != 0]
    print(json.dumps(do_to_pincodes, indent=2))

    # %%

    now_compute = 0
    for pincode in asins:
        now_compute += len(asins[pincode])

    print("Number of results computed -", prev)
    print("Number of results to compute(now) -", now_compute)
    print("Number of results to compute(total) -", total_items)
    # print(f"Estimated time - {len(do_to_pincodes) * len(asins_) * 4.2 / 60} mins")

    # %%

    # try:
    #     with concurrent.futures.ThreadPoolExecutor(
    #         max_workers=int(len(pincodes) / 5)
    #     ) as executor:
    #         executor.map(multi_thread, pincodes)
    # except Exception as e:
    #     print(e)
    # finally:
    #     with open("buybox.txt", "w") as w:
    #         w.write(json.dumps(list(result.queue), indent=2))

    # %%

    loops = 0
    while len(do_to_pincodes) != 0 and loops < 4:
        if loops != 0:
            print(f"Retrying {json.dumps(do_to_pincodes, indent=2)}")
        try:
            for i, pincode in enumerate(do_to_pincodes):
                with Progress(
                    TextColumn("[bold blue]{task.description}"),
                    BarColumn(),
                    "[progress.percentage]{task.percentage:>3.0f}%",
                    TimeElapsedColumn(),
                    TimeRemainingColumn(),
                ) as progress:
                    task = progress.add_task(
                        f"({(i + 1)}/{len(do_to_pincodes)}){pincode} ",
                        total=len(asins[pincode]),
                    )
                    multi_thread(
                        pincode, proxy_type, result, killed, asins, progress, task
                    )
                    progress.stop_task(task)
                    with open(os.path.join(APP_DIR, "buybox.txt"), "w") as w:
                        w.write(json.dumps(list(result.queue), indent=2))
        except Exception as e:
            print(e)
        finally:
            with open(os.path.join(APP_DIR, "buybox.txt"), "w") as w:
                w.write(json.dumps(list(result.queue), indent=2))
        do_to_pincodes = list(killed.queue)
        while not killed.empty():
            killed.get()
        loops += 1
        time.sleep(90)

    # %%

    print(f"Killed asins {json.dumps(list(killed.queue))}")
    print(
        f"Number of results computed - {len(list(result.queue)) - prev}/{now_compute}"
    )

    # %%

    add_bogus_values(result)
    print("Number of results after bogus entries -", len(list(result.queue)))

    # %%

    with open(os.path.join(APP_DIR, "buybox_bogus.txt"), "w") as w:
        w.write(json.dumps(list(result.queue), indent=2))
    with open(os.path.join(APP_DIR, "buybox.txt"), "r") as f:
        with open(os.path.join(APP_DIR, "buybox.txt.bak"), "w") as w:
            w.write(f.read())

    # %%

    return now_compute - (len(list(result.queue)) - prev)


# %%


def main(proxy_type: str = "None"):
    loops = 0
    while True:
        _ = scrape_once(proxy_type)
        with open(os.path.join(APP_DIR, "buybox_bogus.txt"), "r") as f:
            items_done = eval(f.read())
        if len(items_done) >= total_items:
            return
        countdown_timer(60 * max(loops+1, 15))
        loops += 1
        if loops > 30:
            break


# %%


def write():
    write_data(buybox_range)
