import json
import os
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

import requests
from dateutil import parser
from rich import print
from rich.progress import (BarColumn, Progress, TextColumn, TimeElapsedColumn,
                           TimeRemainingColumn)

from api.get_access_token import get_access_token
from google.get_data import get_values
from google.write_data import update_values
from settings.config import APP_DIR, brand_orders_sheet_id, orders_range

# %%

access_token = get_access_token()
headers = {
    "accept": "application/json",
    "x-amz-access-token": access_token,
}

# %%


def get_data():
    data = get_values(orders_range, brand_orders_sheet_id)
    if data is not None:
        data = data["values"]
        return data
    raise Exception("Couldn't fetch data")


# %%


def create_return_report(offset):
    url = "https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/reports"

    if offset == 2:
        startDate = str(datetime.today().date() - timedelta(days=180))
        endDate = str(datetime.today().date() - timedelta(days=120))
    elif offset == 1:
        startDate = str(datetime.today().date() - timedelta(days=120))
        endDate = str(datetime.today().date() - timedelta(days=60))
    else:
        startDate = str(datetime.today().date() - timedelta(days=60))
        endDate = str(datetime.today().date())

    payload = {
        "marketplaceIds": ["A21TJRUUN4KGV"],
        "reportType": "GET_XML_RETURNS_DATA_BY_RETURN_DATE",
        "dataStartTime": startDate,
        "dataEndTime": endDate,
    }

    create_report_response = requests.post(url, headers=headers, json=payload)

    report_id = create_report_response.json()["reportId"]
    return report_id


# %%


def get_return_doc_link(report_id):
    url = f"https://sellingpartnerapi-eu.amazon.com/reports/2021-06-30/reports/{report_id}"
    check_report_response = requests.get(url, headers=headers)

    loops = 0
    prev_status = ""
    while check_report_response.json()["processingStatus"] != "DONE":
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


def download_return_doc(url: str, offset: int):
    path = os.path.join(APP_DIR, f"return_report{offset}.xml")
    try:
        with requests.get(url, stream=True, timeout=60) as doc_response:
            doc_response.raise_for_status()  # Raise exception for HTTP errors

            # Save to a temporary file (optional)
            with open(path, "wb") as f:
                for chunk in doc_response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

        print("✅ Report downloaded successfully.")

    except requests.exceptions.Timeout:
        print(
            "⏱️ Request timed out. Try increasing the timeout or checking your connection."
        )
        raise Exception("Couldn't get report in time")
    except requests.exceptions.RequestException as e:
        print(f"❌ Error downloading report: {e}")
        raise Exception(e)


# %%


def get_return_report(get_new_report):
    if get_new_report:
        for i in range(3):
            print(f"Creating new report - {i}")
            report_id = create_return_report(i)
            print(f"New report - {report_id}")
            doc_url = get_return_doc_link(report_id)
            print("Got document url")
            download_return_doc(doc_url, i)

    content = ET.Element("root")
    with open(os.path.join(APP_DIR, "return_report0.xml"), "r") as f:
        content0 = ET.fromstring(f.read())
    with open(os.path.join(APP_DIR, "return_report1.xml"), "r") as f:
        content1 = ET.fromstring(f.read())
    with open(os.path.join(APP_DIR, "return_report2.xml"), "r") as f:
        content2 = ET.fromstring(f.read())

    for item in content0.findall(".//return_details"):
        content.append(item)
    for item in content1.findall(".//return_details"):
        content.append(item)
    for item in content2.findall(".//return_details"):
        content.append(item)

    return content


# %%


def get_order_info(order_id, report):
    result = []
    retry = True
    loops = 0
    while retry and loops < 2:
        result = []
        retry = False
        try:
            url = f"https://sellingpartnerapi-eu.amazon.com/orders/v0/orders/{order_id}"
            order_response = requests.get(url, headers=headers)
            if order_response.status_code == 429:
                retry = True
                loops += 1
                continue

            order_data = order_response.json()
            if order_data.get("payload"):
                url = url + "/orderItems"
                item_response = requests.get(url, headers=headers)
                if item_response.status_code == 429:
                    retry = True
                    loops += 1
                    continue

                item_data = item_response.json()
                result.append(order_id)
                result.append("")
                result.append("")

                if "PurchaseDate" in order_data["payload"]:
                    # result.append(order_data["payload"]["PurchaseDate"])
                    purchaseDate = str(
                        parser.parse(order_data["payload"]["PurchaseDate"])
                        .date()
                        .strftime("%d-%b")
                    )
                    result.append(purchaseDate)
                else:
                    result.append("-")

                if "OrderStatus" in order_data["payload"]:
                    result.append(order_data["payload"]["OrderStatus"])
                else:
                    result.append("-")

                return_reason = ""
                return_type = ""
                return_date = ""
                return_status = ""
                for item in report:
                    if item["order_id"] == order_id:
                        return_reason += item["return_reason"] + "\n"
                        return_type += item["return_type"] + "\n"
                        # return_type += item["return_date"] + '\n'
                        return_date += (
                            str(
                                parser.parse(item["return_date"])
                                .date()
                                .strftime("%d-%b")
                            )
                            + "\n"
                        )
                        return_status += item["return_status"] + "\n"

                result.append(return_reason.strip())
                result.append(return_type.strip())
                result.append(return_date.strip())
                result.append(return_status.strip())

                price = ""
                quantity = ""
                if item_data.get("payload"):
                    for item in item_data["payload"]["OrderItems"]:
                        if item.get("ItemPrice"):
                            price += str(item["ItemPrice"]["Amount"]) + " | "
                            quantity += str( item["QuantityOrdered"]) + " | "
                        if item.get("ShippingPrice"):
                            price += str(item["ItemPrice"]["Amount"]) + " | "
                        result.append(item["SellerSKU"])
                        result.append(item["ASIN"])
                else:
                    result.append("-")
                    result.append("-")

                result[1] = price
                result[2] = quantity
        except Exception as e:
            print(f"Error {e}")
            loops += 1
            retry = True

    if len(result) == 0:
        result.append(order_id)
    return result


# %%


def pad_data(result: list):
    max_len = 0
    for row in result:
        max_len = max(max_len, len(row))

    for row in result:
        while len(row) < max_len:
            row.append("")


# %%


def xml_to_json(report):
    result = []
    items = report.findall(".//return_details")
    for item in items:
        info = {
            "return_reason": item.find("item_details/return_reason_code").text,
            "resolution": item.find("item_details/resolution").text,
            "refund_ammount": item.find("item_details/refund_amount").text,
            "order_id": item.find("order_id").text,
            "return_request_status": item.find("return_request_status").text,
            "return_type": item.find("return_type").text,
            "label_to_be_paid_by": item.find("label_to_be_paid_by").text,
            "return_date": item.find("return_request_date").text,
            "return_status": item.find("return_request_status").text,
        }
        result.append(info)

    return result


# %%


def main(get_new_report):
    xml_report = get_return_report(get_new_report)
    report = xml_to_json(xml_report)

    data = get_data()
    order_ids = [row[0].strip() for row in data[1:] if row[0] != ""]
    result = [
        [
            "Order ID",
            "Price",
            "Quantity",
            "Purchase Date",
            "Order Status",
            "Return Reason Code",
            "Return Type",
            "Return Date",
            "Return Status",
            "SKU",
            "ASIN",
        ]
    ]
    with Progress(
        TextColumn("[bold blue]{task.description}"),
        BarColumn(),
        "[progress.percentage]{task.percentage:>3.0f}%",
        TimeElapsedColumn(),
        TimeRemainingColumn(),
    ) as progress:
        task = progress.add_task(
            "Orders",
            total=len(order_ids),
        )
        for order_id in order_ids:
            result.append(get_order_info(order_id, report))
            progress.advance(task, advance=1)
            time.sleep(2)

    pad_data(result)
    update_values(
        orders_range, result, brand_orders_sheet_id, shift_old=False, user_entered=True
    )


# %%

if __name__ == "__main__":
    main(False)
