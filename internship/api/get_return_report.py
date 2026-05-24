import json
from datetime import datetime, timedelta

import requests

from api.get_access_token import get_access_token

# %%

access_token = get_access_token()

# %%

url = "https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/reports"

headers = {
    "accept": "application/json",
    "x-amz-access-token": access_token,
}
payload = {
    "marketplaceIds": ["A21TJRUUN4KGV"],
    "reportType": "GET_XML_RETURNS_DATA_BY_RETURN_DATE",
    "dataStartTime": str(datetime.today().date() - timedelta(days=60)),
    "dataEndTime": str(datetime.today().date()),
}

create_report_response = requests.post(url, headers=headers, json=payload)

print(json.dumps(create_report_response.json(), indent=2))
report_id = create_report_response.json()["reportId"]
print(create_report_response.status_code)

# %%

url = f"https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/reports/{report_id}"
check_report_response = requests.get(url, headers=headers)
print(json.dumps(check_report_response.json(), indent=2))
if check_report_response.json()["processingStatus"] == "DONE":
    doc_id = check_report_response.json()["reportDocumentId"]
else:
    doc_id = ""

# %%

url = f"https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/documents/{doc_id}"
report_doc_response = requests.get(url, headers=headers)
print(json.dumps(report_doc_response.json(), indent=2))

# %%

url = report_doc_response.json()["url"]
try:
    with requests.get(url, stream=True, timeout=60) as doc_response:
        doc_response.raise_for_status()  # Raise exception for HTTP errors

        # Save to a temporary file (optional)
        with open("report.xml", "wb") as f:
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
