# Ranking
> Get the ranking of various product listings according to the pincode and keywords
> This is the NOT the no_history version, ie a new session is created for each keyword, pincode pair

## Contents
- google_sheets
  - get_data.py
    - Function handling how to get data from google sheets using google sheets API for buybox
  - write_data.py
    - Function handling how to write data from google sheets using google sheets API for buybox
    - Convert the json data into CSV
    - We no longer store the ranking data in the google sheets as it consumes too much space
- scrapper
  - scrapper.py
    - The main scrapper function lives here
    - Used by the ThreadPoolExecutor
  - parse_one_page.py
    - Main scrapping function that scrapes out the data out of the fetched raw HTML
- utils
  - adjust_rank.py
    - Used to adjust a rank into organic ranking
  - mappable_tuples.py
    - Used to make tuples of keywords and pincodes to enable proper multithreading
  - parent_child_mapping.py
    - Get the parent child mapping for the parent asins using google sheets
  - remove_done.py
    - Remove the items done in the previous iteration to not repeat the same work
  - remove_emojis.py
    - Remove unparseable information from the html raw text so that parsel can parse it properly
- globals.py
  - Contains various global variables used in various functions
  - Contains asins, mappable_tuples, etc
- main.py
  - Executes the various functions mentioned above
  - Contains the ThreadPoolExecutor that multithreads the scrapping for each of the pincodes
