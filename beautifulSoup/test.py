import time
from concurrent.futures import ThreadPoolExecutor

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

options = Options()
options.set_preference("general.useragent.override",
                       "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36")
options.add_argument("--headless")  # Run in headless mode
options.add_argument("--disable-gpu")  # Disable GPU acceleration
options.add_argument("--no-sandbox")  # Avoid issues in Linux environments
options.add_argument("--disable-dev-shm-usage")
options.set_preference("privacy.resistFingerprinting", True)
options.set_preference("privacy.trackingprotection.enabled", True)
options.set_preference("network.http.referer.spoofSource", True)

firefox_profile = webdriver.FirefoxProfile()
firefox_profile.set_preference(
    "permissions.default.image", 2)  # Block all images
firefox_profile.set_preference(
    "dom.ipc.plugins.enabled.libflashplayer.so", "false")  # Disable Flash
firefox_profile.set_preference("media.autoplay.default", 0)  # Disable autoplay
firefox_profile.set_preference(
    "browser.cache.disk.enable", False)  # Disable cache
firefox_profile.set_preference("privacy.trackingprotection.enabled", True)
firefox_profile.set_preference(
    "privacy.trackingprotection.pbmode.enabled", True)

options.profile = firefox_profile

urls = [
    "https://www.amazon.in/dp/B08N5WRWNW",
    "https://www.amazon.in/",
    "https://www.amazon.in/dp/B08XJG8MQM",
    "https://www.amazon.in/dp/B08N5WRWNW",
    "https://www.amazon.in/",
    "https://www.amazon.in/dp/B08XJG8MQM",
]


def scrape_page(pincode):
    res = []
    for url in urls:
        try:
            driver = webdriver.Firefox(options=options)
            driver.get(url)

            wait = WebDriverWait(driver, 10)

            # Click on the location/pin code field
            time.sleep(2)
            element = wait.until(EC.element_to_be_clickable(
                (By.ID, "nav-global-location-popover-link")))
            element.click()

            # Enter a new PIN code
            pin_input = wait.until(EC.element_to_be_clickable(
                (By.ID, "GLUXZipUpdateInput")))
            pin_input.clear()
            pin_input.send_keys(pincode)  # Change this to the desired PIN code
            pin_input.send_keys(Keys.RETURN)

            pin = wait.until(EC.text_to_be_present_in_element(
                (By.XPATH, '//*[@id="glow-ingress-line2"]'), "160047"))
            print(pin)  # Scrape the updated content
            print(url)  # Scrape the updated content

            driver.quit()
            res.append(f"Done {url}")
        except Exception as err:
            res.append(f"err {url}")

    return res


pincodes = [
    "160047",
]
# Run multiple threads
with ThreadPoolExecutor(max_workers=6) as executor:
    results = list(executor.map(scrape_page, pincodes))

# Print results
for result in results:
    for res in result:
        print(res)
