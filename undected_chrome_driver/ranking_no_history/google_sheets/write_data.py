import httpx
from ranking_no_history.globals import total_items


def write_data(base_url: str):
    with open("ranking_no_history.txt", "r") as f:
        result = eval(f.read())

    headers_ = {"Content-Type": "application/json"}
    r = httpx.post(
        f"{base_url}?type=ranking&sheet=Scraped_data",
        json=result,
        headers=headers_,
        follow_redirects=True,
        timeout=20
    )
    print(r.text)

    if r.text == "Done!" and len(result) == total_items:
        with open("ranking_no_history.txt", "w") as w:
            w.write("[]")
    else:
        print("All items not done yet")
