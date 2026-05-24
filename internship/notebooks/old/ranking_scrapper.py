import os
import time

import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

def printProgressBar (iteration, total, prefix = '', suffix = '', decimals = 1, length = 100, fill = '█', printEnd = "\r"):
    """
    Call in a loop to create terminal progress bar
    @params:
        iteration   - Required  : current iteration (Int)
        total       - Required  : total iterations (Int)
        prefix      - Optional  : prefix string (Str)
        suffix      - Optional  : suffix string (Str)
        decimals    - Optional  : positive number of decimals in percent complete (Int)
        length      - Optional  : character length of bar (Int)
        fill        - Optional  : bar fill character (Str)
        printEnd    - Optional  : end character (e.g. "\r", "\r\n") (Str)
    """
    percent = ("{0:." + str(decimals) + "f}").format(100 * (iteration / float(total)))
    filledLength = int(length * iteration // total)
    bar = fill * filledLength + '-' * (length - filledLength)
    print(f'\r{prefix} |{bar}| {iteration}/{total} {suffix}', end = printEnd)
    # Print New Line on Complete
    if iteration == total: 
        print()

def scrape_item(data):
    for pincode in pincodes:
        changedPin = True
        for asin_to_find,keywords in data.items():
            for keyword in keywords:
                search_term = "+".join(keyword.split(" ")).lower()
                found_asin = False
                page = 1
                while not found_asin:
                    driver.get(
                        "https://www.amazon.in/s?k=" + search_term + "&page=" + str(page)
                    )
                    time.sleep(1)
                    try:
                        if changedPin == True:
                            location_ele = driver.find_element(
                                By.XPATH, '//*[@id="nav-global-location-popover-link"]'
                            )
                            location_ele.click()
                            time.sleep(1)
                            location_input = driver.find_element(
                                By.XPATH, '//*[@id="GLUXZipUpdateInput"]'
                            )
                            location_input.clear()
                            location_input.send_keys(pincode)
                            location_btn = driver.find_element(
                                By.XPATH, '//*[@id="GLUXZipUpdate"]'
                            )
                            location_btn.click()
                            time.sleep(2)
                            changedPin=False
                        try:
                            divs = driver.find_elements(
                                By.CSS_SELECTOR, f'div[data-asin="{asin_to_find}"]'
                            )
                            if len(divs) == 0:
                                page += 1
                                if page > max_pages:
                                    # print(
                                    #     f"item {asin_to_find} not found in {max_pages} pages on pin {pincode}"
                                    # )
                                    output[len(output)] = {
                                        "pincode": pincode,
                                        "keyword": keyword,
                                        "asin": asin_to_find,
                                        "rank": ">96",
                                    }
                                    printProgressBar(len(output) + 1, length_all, prefix = 'Progress:', suffix = 'Complete', length = 80)
                                    break
                            for div in divs:
                                try:
                                    anchor = div.find_elements(By.TAG_NAME, "a")
                                    href = anchor[0].get_attribute("href")
                                    if "ref=sr_1_" in href:
                                        try:
                                            rank = int(
                                                href.split("ref=sr_1_")[1].split("?")[0]
                                            )
                                            if page == 1:
                                                if rank <= 4 or (rank >= 21 and rank <= 24):
                                                    break

                                                if rank <= 20:
                                                    rank -= 4
                                                elif rank > 24 and rank <= 56:
                                                    rank -= 8

                                            if page == 2:
                                                if (rank >= 49 and rank <= 52) or (
                                                    rank >= 69 and rank <= 72
                                                ):
                                                    break

                                                if rank <= 68:
                                                    rank -= 4
                                                elif rank > 72 and rank <= 104:
                                                    rank -= 8

                                        except:
                                            rank = href.split("ref=sr_1_")[1].split("?")[0]

                                        output[len(output)] = {
                                            "pincode": pincode,
                                            "keyword": keyword,
                                            "asin": asin_to_find,
                                            "rank": rank,
                                        }
                                        printProgressBar(len(output) + 1, length_all, prefix = 'Progress:', suffix = 'Complete', length = 80)
                                        found_asin = True
                                        # print(f"item {asin_to_find} found on pin {pincode}")
                                except:
                                    print("anchor error")
                                    page += 1
                                    if page > max_pages:
                                        # print(
                                        #     f"item {asin_to_find} not found in {max_pages} pages on pin {pincode}"
                                        # )
                                        output[len(output)] = {
                                            "pincode": pincode,
                                            "keyword": keyword,
                                            "asin": asin_to_find,
                                            "rank": ">96",
                                        }
                                        printProgressBar(len(output) + 1, length_all, prefix = 'Progress:', suffix = 'Complete', length = 80)
                                        break
                        except:
                            page += 1
                            if page > max_pages:
                                # print(
                                #     f"item {asin_to_find} not found in {max_pages} pages on pin {pincode}"
                                # )
                                output[len(output)] = {
                                    "pincode": pincode,
                                    "keyword": keyword,
                                    "asin": asin_to_find,
                                    "rank": ">96",
                                }
                                printProgressBar(len(output) + 1, length_all, prefix = 'Progress:', suffix = 'Complete', length = 80)
                                break
                    except:
                        print("cannot find change location btn")
                        output[len(output)] = {
                            "pincode": pincode,
                            "keyword": keyword,
                            "asin": asin_to_find,
                            "rank": "-",
                        }
                        printProgressBar(len(output) + 1, length_all, prefix = 'Progress:', suffix = 'Complete', length = 80)
                        time.sleep(1)
                        break


options = Options()
# options.add_argument("--headless=new")
options.add_argument("--incognito")
path = os.getcwd() + "/chromedriver.exe"
service = Service(executable_path=path)
driver = webdriver.Chrome(service=service, options=options)
pincodes = ["110001", "700001", "400008", "560056"]
max_pages = 2
data_in = eval(
    requests.get(
        "https://script.google.com/a/macros/ecommasters.in/s/AKfycbxugMsk0xHYo1-Fz3HIkgc9b6M9OtvjNjyMbymKVctiz1Cw1w7S6xmgSr497AXP8o0j/exec?sheet=EB_DATA"
    ).text
)
data_in = data_in[1:]
time.sleep(2)

length_all = 0
data_fin = {}
for data in data_in:
    if ((len(str(data[3])) > 1) and (data[4]!="#VALUE!")) :
        data_fin[data[0]] = []
        for keyword in data[4:]:
            if keyword != "":
                data_fin[data[0]].append(keyword)
                length_all += 1

output = {}

# Initial call to print 0% progress
printProgressBar(0, length_all, prefix = 'Progress:', suffix = 'Complete', length = 80)

start_time = time.time()
scrape_item(data_fin)
print("--- %s seconds ---" % (time.time() - start_time))

r = requests.post(
    "https://script.google.com/a/macros/ecommasters.in/s/AKfycbxugMsk0xHYo1-Fz3HIkgc9b6M9OtvjNjyMbymKVctiz1Cw1w7S6xmgSr497AXP8o0j/exec?type=ranking&sheet=EB_RANK",
    json=output,
)
r.text