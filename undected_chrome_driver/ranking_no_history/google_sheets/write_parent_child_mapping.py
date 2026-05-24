import httpx
from ranking_no_history.config import base_url

def write():
    with open("new_parent_child_mapping.txt", "r") as f:
        mapping = eval(f.read())
        res = []
        for parent in mapping:
            for child in mapping[parent]:
                res.append(
                    {
                        "parent_asin": parent,
                        "asin": child,
                    }
                )

    headers_ = {"Content-Type": "application/json"}
    r = httpx.post(
        f"{base_url}?type=parent_child_mapping&sheet=Parent_child_mapping",
        json=res,
        headers=headers_,
        follow_redirects=True,
        timeout=20
    )
    print(r.text)

