from datetime import datetime
from dateutil import parser


def calc_tod(dates: list, today):
    today = parser.parse(today).date()
    tod = 20
    for date in dates:
        date = date.strip()
        if date.count(',') > 1:
            date = date.rsplit(',', 1)[0]
        if date != "":
            try:
                if "today" in date.lower():
                    tod = min(tod, 0)
                elif "tomorrow" in date.lower():
                    tod = min(tod, 1)
                elif "-" in date.lower():
                    date = datetime.strptime(date.split("-")[1].strip() + f" {today.year}", "%d %b %Y")
                    tod = min(tod, (date.date() - today).days)
                else:
                    date = datetime.strptime(date + f" {today.year}", "%a, %d %b %Y")
                    tod = min(tod, (date.date() - today).days)
            except Exception as e:
                print(e)
                print(f"Failed to parse {date}")

    return tod


def update_tod(objs: list[dict]):
    for o in objs:
        d = [
            o["normal_delivery"],
            o["fastest_delivery"],
        ]
        o["tod"] = calc_tod(d, o["today"])
        min_tod = o["tod"]
        for i in range(5):
            d = [
                o[f"norm{i}"],
                o[f"fast{i}"],
            ]
            o[f"tod{i + 1}"] = calc_tod(d, o["today"])
            min_tod = min(min_tod, o[f"tod{i + 1}"])
        o["min tod"] = min_tod
        o["total tod"] = o["tod"] - o["min tod"]

    return objs


if __name__ == "__main__":
    objs = [
        {
            "pincode": "500001",
            "keyword": "resin art kit",
            "parent_asin": "B0CQJWV4PD",
            "asin": "B0CQJWV4PD",
            "rank": 5,
            "sold": "400+ bought in past month",
            "price": "\u20b9499",
            "normal_delivery": "Sat, 28 Jun ",
            "fastest_delivery": "Tomorrow, 27 Jun ",
            "ltd": "No",
            "norm0": "Sat, 28 Jun ",
            "fast0": "Tomorrow, 27 Jun ",
            "norm1": "",
            "fast1": "",
            "norm2": "Sat, 28 Jun ",
            "fast2": "Tomorrow, 27 Jun ",
            "norm3": "Sat, 28 Jun ",
            "fast3": "Tomorrow, 27 Jun ",
            "norm4": "Sat, 28 Jun ",
            "fast4": "",
        }
    ]
    update_tod(objs)
    print(objs)
