import copy
import queue
from datetime import datetime, timedelta

from buybox.globals import asins_
from settings.config import mizorum_pincode, tripura_pincode


def add_bogus_values(result: queue.Queue):
    today = datetime.today()
    future_date = today + timedelta(days=10)
    late_date = future_date.strftime("%A, %d %B")
    today = datetime.today().strftime("%A, %d %B").replace(" 0", " ")
    for asin in asins_:
        base_info = {
            "asin": asin,
            "price": 0,
            "seller": "",
            "fullfilment": "",
            "fastest_delivery": "",
            "best_seller1": "",
            "best_seller2": "",
            "best_seller3": "",
            "stars": "",
            "total_ratings": "",
            "today": today,
            "limited_time_deal": "",
            "learn_more_tags": "",
            "star5": "",
            "star4": "",
            "star3": "",
            "star2": "",
            "star1": "",
            "breadcrums": "",
            "parent_asin": asin,  # Directly set it here
            "num_other_sellers": "",
            "other_sellers": "",
        }

        for pincode, city, state, normal_delivery in [
            (mizorum_pincode, "Aizawl", "Mizoram", late_date),
            (tripura_pincode, "Agartala", "Tripura", "Today"),
        ]:
            info = copy.deepcopy(base_info)
            info.update(
                {
                    "pincode": str(pincode),
                    "city": city,
                    "state": state,
                    "normal_delivery": normal_delivery,
                }
            )
            result.put(info)
