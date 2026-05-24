import gzip
import json
import os
import shutil
import time
from datetime import datetime, timedelta, timezone

import requests

from api.get_access_token import get_access_token
from settings.config import APP_DIR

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


# %%


def get_report_id():
    url = "https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/reports"

    startDate, endDate = get_dates()
    headers = {
        "accept": "application/json",
        "x-amz-access-token": access_token,
    }
    payload = {
        "marketplaceIds": ["A21TJRUUN4KGV"],
        "reportType": "GET_BRAND_ANALYTICS_SEARCH_QUERY_PERFORMANCE_REPORT",
        "dataStartTime": startDate,
        "dataEndTime": endDate,
        "reportOptions": {
            "reportPeriod": "MONTH",
            "asin": "B0CG9T2RQJ B0CG9ZC1WK B0CG9TF4MK B0CG9WX5YY B0CG9XZS42 B0CG9VWGBT B0CQJWCP1Q B0CQJWV4PD B0CQJWKMY8 B0CQCSDMF3 B0DL5Q78BV B0DL5SN9XJ B0DLVGWRVJ B0DR9BGVDJ B0DRDC3KQ4 B0DRDD3D14",
        },
    }

    create_report_response = requests.post(url, headers=headers, json=payload)

    report_id = create_report_response.json()["reportId"]
    return report_id


# %%


def get_document_link(report_id):
    url = f"https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/reports/{report_id}"
    headers = {
        "accept": "application/json",
        "x-amz-access-token": access_token,
    }
    check_report_response = requests.get(url, headers=headers)
    loops = 0
    while check_report_response.json()["processingStatus"] != "DONE":
        print(f"ProcessingStatus - {check_report_response.json()['processingStatus']}")
        if (
            check_report_response.json()["processingStatus"] == "FATAL"
            or check_report_response.json()["processingStatus"] == "CANCELLED"
        ):
            print(json.dumps(check_report_response.json(), indent=2))
            raise Exception("Failed to generate return report")

        time.sleep(30)
        check_report_response = requests.get(url, headers=headers)
        loops += 1
        if loops > 3:
            raise Exception("Taking too long to generate return report")

    doc_id = check_report_response.json()["reportDocumentId"]

    url = (
        f"https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/documents/{doc_id}"
    )
    report_doc_response = requests.get(url, headers=headers)
    url = report_doc_response.json()["url"]

    return url


# %%


def download_document(url):
    try:
        with requests.get(url, stream=True, timeout=60) as doc_response:
            doc_response.raise_for_status()  # Raise exception for HTTP errors

            # Save to a temporary file (optional)
            with open(os.path.join(APP_DIR, "report.gz"), "wb") as f:
                for chunk in doc_response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

        print("✅ Report downloaded successfully.")

    except requests.exceptions.Timeout:
        print(
            "⏱️ Request timed out. Try increasing the timeout or checking your connection."
        )
    except requests.exceptions.RequestException as e:
        print(f"❌ Error downloading report: {e}")


# %%


def decompress_gz_to_csv(gz_path, json_path):
    with gzip.open(os.path.join(APP_DIR, gz_path), "rb") as f_in:
        with open(os.path.join(APP_DIR, json_path), "wb") as f_out:
            shutil.copyfileobj(f_in, f_out)

    print(f"✅ Decompressed '{gz_path}' to '{json_path}'")


# %%


def segregate_asins(content: list):
    result = {}
    for item in content:
        asin = item["asin"]
        if asin in result:
            result[asin].append(item)
        else:
            result[asin] = [item]

    for key in result:
        result[key] = sorted(result[key],  key=lambda x: x["searchQueryData"]["searchQueryVolume"], reverse=True)

    return result


# %%


def main():
    report_id = get_report_id()
    url = get_document_link(report_id)
    download_document(url)
    decompress_gz_to_csv("report.gz", "report.json")

    with open(os.path.join(APP_DIR, "report.json"), "r") as f:
        content = json.loads(f.read())
        result = segregate_asins(content["dataByAsin"])
        with open(os.path.join(APP_DIR, "seg_report.json"), "w") as w:
            w.write(json.dumps(result, indent=2))
        


# %%

if __name__ == "__main__":
    main()
