import os
import shutil
import sys

max_pages = 2

# Can be "None" "Single" "Multi"
proxy_type = "None"

# MIN > NUMBER OF PINCODES
# MAX TO MAX WORSE CASE PUT 400
max_items = 2000

sheet_id = "1006T7Z_wvZrp_NIF9e5xeBGGBJ9Opzqat5CwKxm_8_g"
ranking_write_data_sheet_id = "1LCtbDO5qGdfFNyifbou4AteK0WTyYbx9aZpmZs2CyQ8"
brand_orders_sheet_id = "1BHMQy2eM59y2nuk6QOgyz9Fe6LHb89pC9teWx8m301U"
parent_child_mapping_range = "Amazon!A:E"
ranking_data_range = "Ranking_data"
keyword_range = "102. TG-Parent Keyword Mapping"
buybox_range = "101. TG-BuyBox Scrapped Data"
buybox_meta_data = "100. TG-Enter ASIN & PIN to track"
buybox_scrapped_data_range = "106. TG-Looker BuyBox Data"
buybox_all_sellers_info_range = "103. TG-BuyBox Other Seller Price"
orders_range = "Orders Status Sheet"


tripura_pincode = 799001
mizorum_pincode = 796001


AMAZON_IN_URL = "https://www.amazon.in/"
AMAZON_IN_HISTORY_URL = "https://www.amazon.in/gp/history"
AMAZON_ADDRESS_CHANGE_URL = (
    "https://www.amazon.in/portal-migration/hz/glow/address-change"
)
AMAZON_CSRF_TOKEN_URL = "https://www.amazon.in//portal-migration/hz/glow/get-rendered-address-selections?storeContext=generic&pageType=Gateway&actionSource=desktop-modal"
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 6.1; Win64; x64; rv:47.0) Gecko/20100101 Firefox/47.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:126.0) Gecko/20100101 Firefox/126.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_4_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.6478.78 Safari/537.36 Edg/126.0.2579.61",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.10 Safari/605.1.1	43.03",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.3	21.05",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.3	17.34",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.3	3.72",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Trailer/93.3.8652.5	2.48",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.	2.48",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.	2.48",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36 OPR/117.0.0.	2.48",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36 Edg/132.0.0.	1.24",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/70.0.3538.102 Safari/537.36 Edge/18.1958	1.24",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:136.0) Gecko/20100101 Firefox/136.	1.24",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.3	1.24",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.6478.78 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_4_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.6478.78 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:126.0) Gecko/20100101 Firefox/126.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_4_1; rv:126.0) Gecko/20100101 Firefox/126.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_4_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.6478.78 Safari/537.36 Edg/126.0.2579.61",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.6478.78 Safari/537.36 OPR/112.0.5197.32",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.6478.78 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.6478.78 Safari/537.36 Vivaldi/6.8.3351.38",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chromium/126.0.6478.78 Safari/537.36",
]

# Get the directory where the script or binary is located


def find_project_root(markers=("pyproject.toml", "requirements.txt", ".git")):
    # Start from where the app is launched
    if getattr(sys, "frozen", False):
        # PyInstaller binary
        path = os.path.dirname(sys.executable)
        return path
    else:
        try:
            # Script file
            path = os.path.abspath(__file__)
        except NameError:
            # REPL or notebook
            path = os.getcwd()

    # Traverse upward looking for a marker
    current = os.path.abspath(path)
    while True:
        if any(os.path.exists(os.path.join(current, marker)) for marker in markers):
            return current

        parent = os.path.dirname(current)
        if parent == current:
            # Reached filesystem root
            break
        current = parent

    raise FileNotFoundError("Project root not found — none of the marker files exist.")


base_path = find_project_root()
final_path = os.path.join(base_path, "data")
os.makedirs(final_path, exist_ok=True)
files = [".env", "client_secret.json", "imperial-rarity-428211-p5-4d84291880f2.json"]
for file in files:
    if not os.path.exists(os.path.join(final_path, file)):
        shutil.copy(os.path.join(base_path, file), os.path.join(final_path, file))
APP_DIR = final_path
