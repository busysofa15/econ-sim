import numpy as np
from agents import *
from parameters import *
from general_business_sector import *
class transactions:
     def __init__(self):
          self.opportunity = np.zeros(4,dtype=np.float32)
          self.total_transactions = np.float32(0)
     def template_tick(self,customers,retailer,potential_customers_mask,retailer_mask,
             market,sector_id,demand,demand_money):
         self.total_transactions = np.float32(0)
         self.potential_customers_id = customers.id[potential_customers_mask]
         self.potential_customers_id = rng.permutation(self.potential_customers_id)
         self.possible_transactions = min(len(self.potential_customers_id),len(market))
         self.potential_market = market[:self.possible_transactions]
         self.potential_customers_id = self.potential_customers_id[:self.possible_transactions]       
         retailer.items_sold[retailer_mask].fill(0)
         retailer.daily_revenue[retailer_mask].fill(0)
         if (len(self.potential_customers_id) >0) and (len(self.potential_market)>0):
            self.item_prices = retailer.selling_price[self.potential_market]
            self.afford_mask = (demand_money[self.potential_customers_id] >= self.item_prices)
            self.final_customers = self.potential_customers_id[self.afford_mask]
            self.final_market = self.potential_market[self.afford_mask]
            self.final_prices = self.item_prices[self.afford_mask]
            if (len(self.final_customers)>0) and (len(self.final_market)>0):
                customers.money[self.final_customers] -= self.final_prices
                np.add.at(retailer.money[retailer_mask],self.final_market,self.final_prices)
                np.add.at(retailer.daily_revenue[retailer_mask],self.final_market,self.final_prices)
                np.add.at(retailer.inventory[retailer_mask],self.final_market, -1)
                np.add.at(retailer.items_sold[retailer_mask],self.final_market,1)
                customers.food_stock[self.final_customers] += 1
                self.total_transactions = np.sum(self.final_prices)
         retailer.items_not_sold[retailer_mask] = np.maximum(0, retailer.items_to_be_sold[retailer_mask] - retailer.items_sold[retailer_mask])
         self.opportunity[sector_id] = np.float32(1) - (((np.sum(self.total_transactions))/(demand+1)))
         self.opportunity[sector_id] = np.clip(self.opportunity[sector_id],0,1)