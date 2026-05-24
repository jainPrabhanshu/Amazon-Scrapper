# BuyBox
> Scrapping the information from the main page of a particular item
> Getting info like limited time deal, ratings, price, time to deliver, etc

## Contents
- google_sheets
  - get_data.py
    - Function handling how to get data from google sheets using google sheets API for buybox
  - write_data.py
    - Function handling how to write data from google sheets using google sheets API for buybox
- scrapper
  - scrapper.py
    - The main scrapper function lives here
    - Used by the ThreadPoolExecutor
  - get_info.py
    - Main scrapping function that scrapes out the data out of the fetched raw HTML
- utils
  - add_bogus.py
    - Used to add the bogus values to Mizoram and Tripura
  - remove_done.py
- globals.py
  - Contains various global variables used in various functions
  - Contains asins, pincodes, cities, states
- main.py
  - Executes the various functions mentioned above
  - Contains the ThreadPoolExecutor that multithreads the scrapping for each of the pincodes
