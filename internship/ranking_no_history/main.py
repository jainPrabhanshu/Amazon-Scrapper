import json
import os
import queue

from rich.progress import (BarColumn, Progress, TextColumn, TimeElapsedColumn,
                           TimeRemainingColumn)

from ranking_no_history.globals import pincodes, setup_queues, compitition_asins
from ranking_no_history.google_sheets.write_data import write_data
from ranking_no_history.scrapper.scrapper import scrape_item
from ranking_no_history.utils.add_bogus import add_bogus_values
from ranking_no_history.utils.add_search_volume import add_search_vol
from ranking_no_history.utils.calculate_tod import update_tod
from ranking_no_history.utils.counter import countdown_timer
from ranking_no_history.utils.generate_report import download_report
from settings.config import APP_DIR, ranking_data_range

# %%


def scrape_once(proxy_type: str = "None"):
    result, killed, keywords, work, download_new_report = setup_queues(pincodes)
    if download_new_report:
        download_report()

    # %%

    with open(os.path.join(APP_DIR, "ranking_no_history.txt"), "r") as f:
        data = f.read()
        with open(os.path.join(APP_DIR, "ranking_no_history.txt.bak"), "w") as w:
            w.write(data)

    # %%

    to_do = len(list(result.queue))

    todo_pincodes = [pincode for pincode in work if len(work[pincode]) != 0]
    print(json.dumps(todo_pincodes, indent=2))

    def print_info():
        print("Number of results computed -", len(list(result.queue)))
        print("Number of total keywords -", len(keywords))
        items = 0
        for pincode in pincodes:
            # print(f"{pincode} - {len(work[pincode])}")
            for keyword in work[pincode]:
                items += len(work[pincode][keyword])
                for parent in work[pincode][keyword]:
                    items += len(compitition_asins[parent])

        print(f"We will computer {items} items")
        print(f"Total at end should be - {items + len(list(result.queue))}")
        print(
            f"Estimated time = {int(len(todo_pincodes) * len(keywords) * 3.3 / 60)} mins"
        )
        return items

    items = print_info()

    # %%

    loops = 0
    while len(todo_pincodes) != 0 and loops < 2:
        if loops != 0:
            print(f"Retrying {json.dumps(todo_pincodes, indent=2)}")
        try:
            for i, pincode in enumerate(todo_pincodes):
                with Progress(
                    TextColumn("[bold blue]{task.description}"),
                    BarColumn(),
                    "[progress.percentage]{task.percentage:>3.0f}%",
                    TimeElapsedColumn(),
                    TimeRemainingColumn(),
                ) as progress:
                    task = progress.add_task(
                        f"({(i + 1)}/{len(todo_pincodes)}){pincode}",
                        total=len(work[pincode]),
                    )
                    scrape_item(
                        pincode, result, killed, work, proxy_type, progress, task
                    )
                    progress.stop_task(task)
                    with open(
                        os.path.join(APP_DIR, "ranking_no_history.txt"), "w"
                    ) as f:
                        f.write(json.dumps(list(result.queue), indent=2))
        except Exception as e:
            print(e)
        finally:
            with open(os.path.join(APP_DIR, "ranking_no_history.txt"), "w") as f:
                f.write(json.dumps(list(result.queue), indent=2))
        todo_pincodes = list(killed.queue)
        while not killed.empty():
            killed.get()
        loops += 1

    # %%

    print(
        f"Number of results computed - {len(list(result.queue)) - to_do} out of {items}"
    )
    done = items - (len(list(result.queue)) - to_do)

    # %%

    add_bogus_values(result)
    print("Number of results after bogus entries -", len(list(result.queue)))

    # %%

    objs = update_tod(list(result.queue))
    result_ = queue.Queue()
    for obj in objs:
        result_.put(obj)

    # %%

    result_ = add_search_vol(result_)

    # %%

    with open(os.path.join(APP_DIR, "ranking_no_history.txt"), "r") as f:
        data = f.read()
        with open(os.path.join(APP_DIR, "ranking_no_history.txt.bak"), "w") as w:
            w.write(data)
    with open(os.path.join(APP_DIR, "ranking_no_history_bogus.txt"), "w") as f:
        f.write(json.dumps(list(result_.queue), indent=2))

    # %%
    return done


def main(proxy_type: str = "None"):
    retry = 0
    while retry < 2:
        scrape_once(proxy_type)
        countdown_timer(60 * 15)
        retry += 1


def write():
    # write_to_csv("ranking_no_history_bogus.txt", "ranking_no_history_bogus.csv")
    write_data(ranking_data_range)
