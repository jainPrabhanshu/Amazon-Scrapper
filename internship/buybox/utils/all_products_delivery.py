import copy

from buybox.globals import asins_ as asins_list
from google.write_data import update_values
from settings.config import buybox_all_sellers_info_range, sheet_id

# %%


def main(data: list):
    asins = copy.deepcopy(asins_list)
    header = data[0]
    pincode_index = 0
    asin_index = 4
    price_index = 5
    seller_index = 6
    fullfilment_index = 7
    other_sellers_index = 25
    for i, item in enumerate(header):
        if "price" == item.lower():
            price_index = i
        elif "pincode" == item.lower():
            pincode_index = i
        elif "aisn" == item.lower():
            asin_index = i
        elif "seller" == item.lower():
            seller_index = i
        elif "fullfilment" == item.lower():
            fullfilment_index = i
        elif "other sellers" == item.lower():
            other_sellers_index = i

    data = data[1:]
    result = []
    all_sellers = set()

    for item in data:
        seller = item[seller_index].strip()
        if seller != "":
            all_sellers.add(seller)
        other_sellers = item[other_sellers_index].split("\n")
        if len(other_sellers[0]) == 0:
            continue
        for other_seller in other_sellers:
            all_sellers.add(other_seller.split("-")[0].strip())

    result_header = ["Pincode", "ASINs"]
    all_sellers = list(all_sellers)
    for seller in all_sellers:
        result_header.append(f"{seller} FBA")
        result_header.append(f"{seller} MFN")
    result.append(result_header)

    for row in data:
        if len(row) < max(
            asin_index,
            price_index,
            seller_index,
            fullfilment_index,
            other_sellers_index,
        ):
            continue

        asin = row[asin_index]
        if asin in asins:
            row_data = ["" for _ in result_header]
            row_data[0] = row[pincode_index]
            row_data[1] = asin
            price = str(row[price_index]).replace("\u20b9", "").replace(",", "")
            seller = row[seller_index]
            fullfilment = row[fullfilment_index]
            if seller == "" or fullfilment == "":
                continue
            row_data[result_header.index(f"{seller} {fullfilment}")] = price
            other_sellers = row[other_sellers_index].split("\n")
            for other_seller in other_sellers:
                if other_seller == "":
                    continue
                seller_data = other_seller.split("-")
                other_seller_name = seller_data[0].strip()
                other_seller_fullfilment = seller_data[1].strip()
                other_seller_price = (
                    seller_data[2].strip().replace("\u20b9", "").replace(",", "")
                )
                index = result_header.index(
                    f"{other_seller_name} {other_seller_fullfilment}"
                )
                row_data[index] = other_seller_price

            # asins.remove(asin)
            result.append(row_data)

    update_values(
        range_name=buybox_all_sellers_info_range,
        values=result,
        write_sheet_id=sheet_id,
        shift_old=False,
        user_entered=True,
        use_service_account=True,
    )
