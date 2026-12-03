import numpy as np
from agents import *
from parameters import *
from general_business_sector import *
class transactions:
     def __init__(self):
          self.opportunity = np.zeros(4,dtype=np.float32)
          self.total_transactions = np.float32(0)
          self.transactions_tech = 0
     def template_tick(self,customers,retailer,potential_customers_mask,retailer_mask,
             market,sector_id,demand,demand_money,goods_services_delivered):
         self.potential_customers_id = customers.id[potential_customers_mask]
         temp_transactions = 0
         self.potential_customers_id = rng.permutation(self.potential_customers_id)
         self.possible_transactions = min(len(self.potential_customers_id),len(market))
         self.potential_market = market[:self.possible_transactions]
         self.potential_customers_id = self.potential_customers_id[:self.possible_transactions]       
         retailer.items_sold[retailer_mask].fill(0)
         retailer.daily_revenue[retailer_mask].fill(0)
         if (len(self.potential_customers_id) >0) and (len(self.potential_market)>0):
            self.item_prices = retailer.selling_price[self.potential_market]
            self.transactions_tech = 0
            self.afford_mask = (demand_money[self.potential_customers_id] >= self.item_prices)
            self.final_customers = self.potential_customers_id[self.afford_mask]
            self.final_market = self.potential_market[self.afford_mask]
            self.final_prices = self.item_prices[self.afford_mask]
            if (len(self.final_customers)>0) and (len(self.final_market)>0):
                customers.money[self.final_customers] -= self.final_prices
                np.add.at(retailer.money,self.final_market,self.final_prices)
                np.add.at(retailer.daily_revenue,self.final_market,self.final_prices)
                np.add.at(retailer.inventory,self.final_market, -1)
                np.add.at(retailer.items_sold,self.final_market,1)
                goods_services_delivered[self.final_customers] += 1
                self.total_transactions += np.sum(self.final_prices)
                temp_transactions = np.sum(self.final_prices)
         retailer.items_not_sold[retailer_mask] = np.maximum(0, retailer.items_to_be_sold[retailer_mask] - retailer.items_sold[retailer_mask])
         self.opportunity[sector_id] = np.float32(1) - (temp_transactions/(demand+1))
         self.opportunity[sector_id] = np.clip(self.opportunity[sector_id],0,1)
     def tick_tech(self,customers,retailer,potential_customers_mask,retailer_mask,
             market,sector_id,demand,demand_money):
        potential_customers_id = customers.id[potential_customers_mask]
        potential_customers_id = rng.permutation(potential_customers_id)
        possible_transactions = min(len(potential_customers_id),len(market))
        potential_market = market[:possible_transactions]
        potential_customers_id = potential_customers_id[:possible_transactions]       
        retailer.items_sold[retailer_mask].fill(0)
        retailer.daily_revenue[retailer_mask].fill(0)
        if (len(potential_customers_id) >0) and (len(potential_market)>0):
            item_prices = (customers.daily_revenue[potential_market])*(retailer.revenue_share[potential_market])
            afford_mask = (demand_money[potential_customers_id] >= item_prices)
            final_customers = potential_customers_id[afford_mask]
            final_market = potential_market[afford_mask]
            final_prices = item_prices[afford_mask]
            if (len(final_customers)>0) and (len(final_market)>0):
                customers.money[final_customers] -= final_prices
                np.add.at(retailer.money,final_market,final_prices)
                np.add.at(retailer.daily_revenue,final_market,final_prices)
                np.add.at(retailer.inventory,final_market, -1)
                np.add.at(retailer.items_sold,final_market,1)
                customers.items_produced_raw[final_customers] *= retailer.tech_production_boost[final_market]
                self.total_transactions += np.sum(final_prices)
                self.transactions_tech = np.sum(final_prices)
        retailer.items_not_sold[retailer_mask] = np.maximum(0, retailer.items_to_be_sold[retailer_mask] - retailer.items_sold[retailer_mask])
        self.opportunity[sector_id] = np.float32(1) - (self.transactions_tech/(demand+1))
        self.opportunity[sector_id] = np.clip(self.opportunity[sector_id],0,1)