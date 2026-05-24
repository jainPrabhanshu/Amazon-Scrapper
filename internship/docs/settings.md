# Settings
> Collection of data used by almost all of the scrappers

## Contents
- config.py
  - base_url = app script base url
  - max_pages = max number of pages to scrape for ranking
  - max_items = max number of searchs/queries to be made in each scrapper session
  - pincodes = list of pincodes to generate the proxy for each pincode
  - proxies = a proxy for each of the pincode
  - sheet_id = id of the google sheets workbook
  - *_range = all of the ranges to read/write from
  - *_pincode = pincodes of special places
  - AMAZON_IN_URL = url to amazon.in
  - AMAZON_IN_HISTORY_URL = amazon url to change history
  - AMAZON_ADDRESS_CHANGE_URL = amazon url to change address
  - AMAZON_CSRF_TOKEN_URL = amazon url to fetch the CSRF token
  - USER_AGENTS = list of user agents to rotates in each pincode
