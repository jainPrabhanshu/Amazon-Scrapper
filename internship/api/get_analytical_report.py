import gzip
import json
import shutil
from datetime import datetime, timedelta, timezone

import requests

from api.get_access_token import get_access_token

# %%
access_token = get_access_token()

# %%


def get_previous_week_range():
    today = datetime.now(timezone.utc).date()

    # Go back to last Sunday
    days_since_sunday = (today.weekday() + 1) % 7  # weekday: Mon=0, Sun=6
    last_sunday = today - timedelta(days=days_since_sunday)

    # Start of previous week (Sunday)
    prev_sunday = last_sunday - timedelta(days=7)
    prev_saturday = prev_sunday + timedelta(days=6)

    return prev_sunday.isoformat(), prev_saturday.isoformat()


# %%

url = "https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/reports"

startDate, endDate = get_previous_week_range()
headers = {
    "accept": "application/json",
    "x-amz-access-token": access_token,
}
payload = {
    "marketplaceIds": ["A21TJRUUN4KGV"],
    "reportType": "GET_BRAND_ANALYTICS_SEARCH_QUERY_PERFORMANCE_REPORT",
    "dataStartTime": datetime.now()
    .date()
    .replace(month=(datetime.now().date().month - 1)).isoformat(),
    "dataEndTime": datetime.now().date().isoformat(),
    "reportOptions": {
        "reportPeriod": "MONTH",
        "asin": "B0CG9T2RQJ B0CG9ZC1WK B0CG9TF4MK B0CG9WX5YY B0CG9XZS42 B0CG9VWGBT B0CQJWCP1Q B0CQJWV4PD B0CQJWKMY8 B0CQCSDMF3 B0DL5Q78BV B0DL5SN9XJ B0DLVGWRVJ B0DR9BGVDJ B0DRDC3KQ4 B0DRDD3D14",
    },
}

create_report_response = requests.post(url, headers=headers, json=payload)

print(json.dumps(create_report_response.json(), indent=2))
report_id = create_report_response.json()["reportId"]
print(create_report_response.status_code)

# %%
url = f"https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/reports/{report_id}"
headers = {
    "accept": "application/json",
    "x-amz-access-token": access_token,
}
check_report_response = requests.get(url, headers=headers)
print(json.dumps(check_report_response.json(), indent=2))
if check_report_response.json()["processingStatus"] == "DONE":
    doc_id = check_report_response.json()["reportDocumentId"]
else:
    doc_id = ""

# %%
# doc_id = "amzn1.spdoc.1.4.eu.5c3e8a92-2b1e-489b-99fb-4904a1435f6c.TCATIHGVTWHG5.23000"
url = f"https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/documents/{doc_id}"
headers = {
    "accept": "application/json",
    "x-amz-access-token": access_token,
}
report_doc_response = requests.get(url, headers=headers)
print(json.dumps(report_doc_response.json(), indent=2))

# %%
url = report_doc_response.json()["url"]
try:
    with requests.get(url, stream=True, timeout=60) as doc_response:
        doc_response.raise_for_status()  # Raise exception for HTTP errors

        # Save to a temporary file (optional)
        with open("report.gz", "wb") as f:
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
    with gzip.open(gz_path, "rb") as f_in:
        with open(json_path, "wb") as f_out:
            shutil.copyfileobj(f_in, f_out)

    print(f"✅ Decompressed '{gz_path}' to '{json_path}'")


# Example usage
decompress_gz_to_csv("report.gz", "report.json")
