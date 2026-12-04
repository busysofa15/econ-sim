from general_business_sector import business_data
import numpy as np
business_info = business_data()

sorted_ids = np.array([0, 1, 2, 4, 5, 6, 7, 8, 9])
items_to_be_sold_unsorted = np.array([7, 2, 14, 0, 9, 5, 18, 3, 11, 6])
business_sectors = np.array([1,1,2,3,1,2,2,1,1,2])
sector_id = 1
market = business_info.market(sorted_ids,items_to_be_sold_unsorted,sector_id,business_sectors)
print(market)

