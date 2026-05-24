from datetime import datetime
from dateutil import parser

#%%

purchaseDate = parser.parse("2025-06-22T05:49:41Z").date().strftime("%d-%b")
print(str(purchaseDate))
