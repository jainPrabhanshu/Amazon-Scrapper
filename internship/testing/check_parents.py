import webbrowser
from google.get_data import get_values

#%%

values = get_values("12. NEW- Keyword Ranking!A:A")["values"]

# %%

v = []
for item in values[1:]:
    v.append(item[0])

v = set(v)

#%%

for item in v:
    url = f"https://www.amazon.in/dp/{item}"
    webbrowser.open(url)
