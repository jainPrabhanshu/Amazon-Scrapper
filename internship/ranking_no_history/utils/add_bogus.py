import copy
import queue
from datetime import datetime

from ranking_no_history.globals import compitition_asins, final_data
from settings.config import mizorum_pincode, tripura_pincode


def add_bogus_values(result: queue.Queue):
    today = str(datetime.now().date())
    for keyword in final_data:
        base_info: dict = {
            "sold": "",
            "price": "",
            "normal_delivery": "",
            "fastest_delivery": "",
            "today": today,
            "ltd": "",
            "norm0": "",
            "fast0": "",
            "norm1": "",
            "fast1": "",
            "norm2": "",
            "fast2": "",
            "norm3": "",
            "fast3": "",
            "norm4": "",
            "fast4": "",
        }
        for parent in final_data[keyword]:
            for pincode, city, state, rank in [
                (mizorum_pincode, "Aizawl", "Mizoram", 128),
                (tripura_pincode, "Agartala", "Tripura", 0),
            ]:
                info = copy.deepcopy(base_info)
                info.update(
                    {
                        "pincode": pincode,
                        "keyword": keyword,
                        "asin": "-",
                        "parent_asin": parent,
                        "city": city,
                        "competitor_entry": False,
                        "rank": rank,
                        "state": state,
                    }
                )
                result.put(info)
        for parent in compitition_asins:
            for compi_asin in compitition_asins[parent]:
                for pincode, city, state, rank in [
                    (mizorum_pincode, "Aizawl", "Mizoram", 128),
                    (tripura_pincode, "Agartala", "Tripura", 0),
                ]:
                    info = copy.deepcopy(base_info)
                    info.update(
                        {
                            "pincode": pincode,
                            "asin": compi_asin,
                            "keyword": keyword,
                            "parent_asin": parent,
                            "city": city,
                            "competitor_entry": True,
                            "rank": rank,
                            "state": state,
                        }
                    )
                    result.put(info)
