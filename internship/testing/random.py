assert {"successful": 1}["successful"] == 1, "Invalid change response"

# %%

import httpx

res = httpx.get("https://www.amazon.in/s?k=steel+bottle+1+ltr&ref=nb_sb_noss")

with open("temp.html", "w") as w:
    w.write(res.text)

