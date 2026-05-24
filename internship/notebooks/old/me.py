import subprocess
import time
import os
import sys
import signal
import atexit
import shutil
import concurrent.futures
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

# --- Helper to access files when bundled with PyInstaller ---
def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

# --- Ensure Java is installed ---
if shutil.which("java") is None:
    print("Java is not installed or not added to PATH. Please install Java.")
    sys.exit(1)

# --- Start Selenium Server ---
selenium_jar = resource_path("selenium-server-4.32.0.jar")
selenium_process = subprocess.Popen(
    ["java", "-jar", selenium_jar, "standalone"],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL
)
time.sleep(5)  # Wait for server to start

# --- Stop Selenium server on exit ---
def cleanup():
    try:
        selenium_process.send_signal(signal.SIGTERM)
    except:
        pass
atexit.register(cleanup)

# --- Path for bundled ChromeDriver ---
chromedriver_path = resource_path("chromedriver")

# --- Set up Chrome options ---
options = Options()
options.add_argument("--incognito")
options.add_argument("--headless")  # You can enable this if you want headless browsing

# --- Create a Service for ChromeDriver ---
service = Service(chromedriver_path)

# --- Scraping logic ---
def adjust_rank(href, page):
    try:
        rank = int(href.split("ref=sr_1_")[1].split("?")[0])
        if page == 1:
            if rank <= 4 or (rank >= 21 and rank <= 24):
                return 0
            if rank <= 20:
                rank -= 4
            elif rank > 24 and rank <= 56:
                rank -= 8
        if page == 2:
            if (rank >= 49 and rank <= 52) or (rank >= 69 and rank <= 72):
                return 0
            if rank <= 68:
                rank -= 4
            elif rank > 72 and rank <= 104:
                rank -= 8
    except:
        rank = href.split("ref=sr_1_")[1].split("?")[0]
    return rank

def scrape_item(item_data):
    output = []
    for pincode in pincodes:
        driver = webdriver.Chrome(service=service, options=options)
        asin_found = False
        page = 1
        while not asin_found:
            driver.get(f"https://www.amazon.in/s?k={item_data['keyword']}&page={page}")
            if page == 1:
                try:
                    wait = WebDriverWait(driver, 10)
                    for i in range(4):
                        try:
                            wait.until(EC.visibility_of_element_located((By.ID, "glow-ingress-block")))
                            break
                        except:
                            driver.quit()
                            driver = webdriver.Chrome(service=service, options=options)
                            time.sleep(1)
                            driver.get(f"https://www.amazon.in/s?k={item_data['keyword']}&page={page}")
                            time.sleep(1)
                    driver.find_element(By.ID, "glow-ingress-block").click()
                    wait.until(EC.visibility_of_element_located((By.ID, "GLUXZipUpdateInput")))
                    location_input = driver.find_element(By.ID, "GLUXZipUpdateInput")
                    location_input.clear()
                    location_input.send_keys(pincode)
                    driver.find_element(By.ID, "GLUXZipUpdate").click()
                    time.sleep(3)
                except Exception as e:
                    print(e)
                    output.append({
                        "pincode": pincode,
                        "keyword": item_data["keyword"],
                        "asin": item_data["asin"],
                        "rank": "---",
                    })
                    break

            divs = driver.find_elements(By.CSS_SELECTOR, f'div[data-asin="{item_data["asin"]}"]')
            if len(divs) == 0:
                page += 1
                if page > max_pages:
                    output.append({
                        "pincode": pincode,
                        "keyword": item_data["keyword"],
                        "asin": item_data["asin"],
                        "rank": ">48",
                    })
                    break
            else:
                for div in divs:
                    try:
                        anchor = div.find_elements(By.TAG_NAME, "a")
                        href = anchor[0].get_attribute("href")
                        if "ref=sr_1_" in href:
                            rank = adjust_rank(href, page)
                            if rank == 0:
                                break
                            output.append({
                                "pincode": pincode,
                                "keyword": item_data["keyword"],
                                "asin": item_data["asin"],
                                "rank": rank,
                            })
                            asin_found = True
                    except:
                        page += 1
                        if page > max_pages:
                            output.append({
                                "pincode": pincode,
                                "keyword": item_data["keyword"],
                                "asin": item_data["asin"],
                                "rank": ">48",
                            })
                            break
        driver.quit()
    return output

# --- Configuration ---
pincodes = ["110001", "400001", "560001", "600011", "500001", "700001", "226001", "320008"]
max_pages = 1

# --- Load input data ---
data_in = eval(
    requests.get(
        "https://script.google.com/macros/s/AKfycbyep2Lu0Dp9gKRBD-GacHxyJP1cpp0x_183X_Y1jKRHWnvf9OFYwLkKd6mhE4gZ4D2kwA/exec?sheet=ASIN"
    ).text
)

final = []
for data in data_in[1:]:
    if (len(str(data[3])) > 1) and (data[4] != "#VALUE!") and (data[4] != "") and (str(data[4]) != "0"):
        keyw = 0
        for keyword in data[3:]:
            final.append({"asin": data[0], "keyword": keyword})
            keyw += 1
            if keyw == 5:
                break

# --- Start scraping ---
start = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=22) as executor:
    results = list(executor.map(scrape_item, final))
out = [item for items in results for item in items]

# --- Send data back ---
r = requests.post(
    "https://script.google.com/macros/s/AKfycbyep2Lu0Dp9gKRBD-GacHxyJP1cpp0x_183X_Y1jKRHWnvf9OFYwLkKd6mhE4gZ4D2kwA/exec?type=ranking&sheet=Ranking",
    json=out,
)
print(r.text)
print(f"Done in {time.time()-start:.2f} seconds")
