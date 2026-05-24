# Ranking_no_history
> Get the ranking of various product listings according to the pincode and keywords
> This is the no_history version, ie we use the same open session on a pincode to search for various keywords saving on number of queries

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
  - add_bogus.py
    - Used to add the bogus values to Mizoram and Tripura
  - adjust_rank.py
    - Used to adjust a rank into organic ranking
  - calculate_tod
    - Used to get the number of days to deliver said items and that tod of its top 5 items on the page
  - mappable_tuples.py
    - Not used now
    - Used to make tuples of keywords and pincodes to enable proper multithreading
  - parent_child_mapping.py
    - Get the parent child mapping for the parent asins using google sheets
  - remove_done.py
    - Remove the items done in the previous iteration to not repeat the same work
  - remove_emojis.py
    - Remove unparseable information from the html raw text so that parsel can parse it properly
- globals.py
  - Contains various global variables used in various functions
  - Contains asins, pincodes, cities, states, work
  - Work dict contains the keywords to be done by all the pincodes for each
    - This enables us to remove some of the keywords from list for a particular pincode if it was done already
- main.py
  - Executes the various functions mentioned above
  - Contains the ThreadPoolExecutor that multithreads the scrapping for each of the pincodes
