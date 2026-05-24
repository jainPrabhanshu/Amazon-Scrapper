import calendar
import gzip
import json
import math
import os
import shutil
import time
from datetime import datetime, timedelta, timezone

import requests
from rich import print

from api.get_access_token import get_access_token
from google.get_data import get_values
from settings.config import APP_DIR, brand_orders_sheet_id, orders_range

# %%

access_token = get_access_token()
headers = {
    "accept": "application/json",
    "x-amz-access-token": access_token,
}

# %%

def get_dates():
    today = datetime.now(timezone.utc).date()

    # First day of this month
    first_day_this_month = today.replace(day=1)

    # Last day of previous month
    last_day_prev_month = first_day_this_month - timedelta(days=1)

    # First day of previous month
    first_day_prev_month = last_day_prev_month.replace(day=1)

    return first_day_prev_month.isoformat(), last_day_prev_month.isoformat()

# def get_dates():
#     today = datetime.now(timezone.utc).date()
#
#     # Go back to last Sunday
#     days_since_sunday = (today.weekday() + 1) % 7  # weekday: Mon=0, Sun=6
#     last_sunday = today - timedelta(days=days_since_sunday)
#
#     # Start of previous week (Sunday)
#     prev_sunday = last_sunday - timedelta(days=7)
#     prev_saturday = prev_sunday + timedelta(days=6)
#
#     return prev_sunday.isoformat(), prev_saturday.isoformat()


# %%


def get_data():
    data = get_values(orders_range, brand_orders_sheet_id)
    if data is not None:
        data = data["values"]
        return data
    raise Exception("Couldn't fetch data")


# %%


def get_report_id(asins):
    url = "https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/reports"

    startDate, endDate = get_dates()

    payload = {
        "marketplaceIds": ["A21TJRUUN4KGV"],
        "reportType": "GET_BRAND_ANALYTICS_SEARCH_QUERY_PERFORMANCE_REPORT",
        "dataStartTime": startDate,
        "dataEndTime": endDate,
        "reportOptions": {
            "reportPeriod": "MONTH",
            "asin": asins,
        },
    }

    create_report_response = requests.post(url, headers=headers, json=payload)
    if create_report_response.status_code == 429:
        print("Rate limiting")
        time.sleep(60)
        create_report_response = requests.post(url, headers=headers, json=payload)
        create_report_response.raise_for_status()

    report_id = create_report_response.json()["reportId"]
    return report_id


# %%


def get_document_link(report_id):
    url = f"https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/reports/{report_id}"
    check_report_response = requests.get(url, headers=headers)
    print(check_report_response.json())

    loops = 0
    prev_status = ""
    while check_report_response.json()["processingStatus"] != "DONE":
        if prev_status == "IN_QUEUE" or prev_status == "IN_PROGRESS":
            loops -= 1
        if check_report_response.json()["processingStatus"] != prev_status:
            print(
                f"ProcessingStatus - {check_report_response.json()['processingStatus']}"
            )
            prev_status = check_report_response.json()["processingStatus"]
        if (
            check_report_response.json()["processingStatus"] == "FATAL"
            or check_report_response.json()["processingStatus"] == "CANCELLED"
        ):
            print(json.dumps(check_report_response.json(), indent=2))
            raise Exception("Failed to generate return report")

        time.sleep(2)
        check_report_response = requests.get(url, headers=headers)
        loops += 1
        if loops > 30:
            print(json.dumps(check_report_response.json(), indent=2))
            raise Exception("Taking too long to generate return report")

    doc_id = check_report_response.json()["reportDocumentId"]
    print(f"Got document id - {doc_id}")

    url = (
        f"https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/documents/{doc_id}"
    )
    report_doc_response = requests.get(url, headers=headers)
    url = report_doc_response.json()["url"]

    return url


# %%


def download_document(url: str, offset: int):
    filename = f"keyword_report{offset}.gz"
    path = os.path.join(APP_DIR, filename)
    try:
        with requests.get(url, stream=True, timeout=60) as doc_response:
            doc_response.raise_for_status()  # Raise exception for HTTP errors

            # Save to a temporary file (optional)
            with open(path, "wb") as f:
                for chunk in doc_response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

        print("✅ Report downloaded successfully.")
        return filename

    except requests.exceptions.Timeout:
        print(
            "⏱️ Request timed out. Try increasing the timeout or checking your connection."
        )
        raise Exception("Couldn't get report in time")
    except requests.exceptions.RequestException as e:
        print(f"❌ Error downloading report: {e}")
        raise Exception(e)


# %%


def decompress_gz_to_json(gz_path, json_path):
    with gzip.open(os.path.join(APP_DIR, gz_path), "rb") as f_in:
        with open(os.path.join(APP_DIR, json_path), "wb") as f_out:
            shutil.copyfileobj(f_in, f_out)

    print(f"✅ Decompressed '{gz_path}' to '{json_path}'")


# %%


def make_keyword_volume():
    i = 0
    days_in_month = calendar.monthrange(datetime.now().year, datetime.now().month)[1]
    # scale_factor = days_in_month / 7
    scale_factor = 1
    result = {}
    while True:
        path = os.path.join(APP_DIR, f"keyword_report{i}.json")
        if os.path.exists(path):
            with open(path, "r") as f:
                content = json.loads(f.read())
            for item in content["dataByAsin"]:
                keyword = item["searchQueryData"]["searchQuery"]
                volume = math.ceil(
                    item["searchQueryData"]["searchQueryVolume"] * scale_factor
                )
                result[keyword] = volume
        else:
            break
        i += 1

    return dict(sorted(result.items(), key=lambda item: item[1], reverse=True))


# %%


def make_list(asins: list[str]) -> list[str]:
    max_items = 18
    result = []
    for i in range(0, len(asins), max_items):
        result.append(" ".join(asins[i : i + max_items]))

    return result


# %%


def main(asins: list[str]):
    asins_list = make_list(asins)
    for i, asin in enumerate(asins_list):
        print(f"Getting report {i + 1}/{len(asins_list)}")
        report_id = get_report_id(asin)
        url = get_document_link(report_id)
        filename = download_document(url, i)
        decompress_gz_to_json(filename, filename.replace(".gz", ".json"))

    res = make_keyword_volume()
    with open(os.path.join(APP_DIR, "keyword_volume.json"), "w") as w:
        w.write(json.dumps(res, indent=2))


# %%

if __name__ == "__main__":
    asins = [
        "B0CQ4TMVG9",
        "B0CQ87NCWG",
        "B0CQ7S9QFZ",
        "B0CQ88JX6M",
        "B0BW9FTXT4",
        "B0CQ4SGXR3",
        "B0CZ6FKNJ8",
        "B0CQ7V4FZZ",
        "B0CQ7QHFPD",
        "B0CZ6KT8SX",
        "B0CZ6L6ZYR",
        "B0CQ4SQ3VG",
        "B0CQ4S1STX",
        "B0CZ71QL2H",
        "B0CZ6SHWZV",
        "B0CQ7VQKWD",
        "B0CQ8G3B9N",
        "B0CZ6MP8B4",
        "B0BVBP6C3Y",
        "B0CQ58F2P9",
        "B0CQ58MKRR",
        "B0CQ5BTDQK",
        "B0CQ58D9HX",
        "B0CQ55YG32",
        "B0FCMMCJBW",
        "B0CQ59XHCW",
        "B0CQ59HYSM",
        "B0CQ57BF23",
        "B0CQ58CT1Z",
        "B0CQ58QDMJ",
        "B0CQ581TW3",
        "B0CQ59VKJK",
        "B0CQ59JT6F",
        "B0CQ5BL1P6",
        "B0FCMMVN95",
        "B0CQ58F6JP",
        "B0CQ57SGTN",
        "B0CQ57GCBZ",
        "B0CQ57BBDP",
        "B0D6CFD2SN",
        "B0D6CRB3PT",
        "B0D6CPXD9T",
        "B0D6CP8773",
        "B0D6CR577K",
        "B0D6CVCZ44",
        "B0D6CKXLPC",
        "B0D6CXJV26",
        "B0D6CXG47F",
        "B0D6CWVBGZ",
        "B0D6W6HPLS",
        "B0D6W4V8N6",
        "B0D6W63JX4",
        "B0D6W7R9VH",
        "B0D6W6PKMH",
        "B0FCMMFSCW",
        "B0D6CV7H9C",
        "B0D6C6S2JV",
        "B0D6CKMCT9",
        "B0D6CFS1XD",
        "B0FCMQ6V3T",
        "B0D6CQMVG7",
        "B0D6D3J8RM",
        "B0D6CFWPB2",
        "B0D6CCFHPH",
        "B0FCML8S9H",
        "B0D6CMPM5Z",
        "B0D6C9QZTJ",
        "B0D6C9VM2Y",
        "B0D6CM1VCC",
        "B0CQ4TZTT7",
        "B0CQ4TVJ1V",
        "B0DL5TT3B1",
        "B0DL5S9NJK",
        "B0DL5Q78BV",
        "B0DL5S1HNX",
        "B0DL5RWSYM",
        "B0DL5SN9XJ",
        "B0DLVG2BFS",
        "B0DLVF925Q",
        "B0DLVGWRVJ",
        "B0DQ5Q7MR5",
        "B0DQ5SR3TV",
        "B0DQ5TMTZV",
        "B0DQ5RD863",
        "B0DQ5LK5T9",
        "B0DQ5PK895",
        "B0DQ5MCP6Y",
        "B0DQ5T31BF",
        "B0DQ5KFMBQ",
        "B0DR9JFTPF",
        "B0DR9NWCKG",
        "B0DR9MVW7T",
        "B0DR9K9F2S",
        "B0DR9JSKGQ",
        "B0DR9L29BG",
        "B0DR9LHJ95",
        "B0DR9KS9JM",
        "B0DR9LNWY7",
        "B0DR9N7Q8F",
        "B0DR9LGNRD",
        "B0DR9LZH6P",
        "B0DR9KFG48",
        "B0DR9LL896",
        "B0DR9HSWP3",
        "B0DR9P2H1V",
        "B0DR9MW2KT",
        "B0DR9KDFXJ",
        "B0DR9MKR78",
        "B0DRCZSP6Q",
        "B0DR9MG4MS",
        "B0DR9MKPYZ",
        "B0DR9BGVDJ",
        "B0DRDGQJ88",
        "B0DRDC3KQ4",
        "B0DRDD3D14",
        "B0DSWJWG3V",
        "B0DSWKKM92",
        "B0DSWKD33H",
        "B0DSWHYY5Z",
    ]

    main(asins)
