from __future__ import annotations
import numpy as np
from agents import *
from general_business_sector import *
from parameters import *
from transactions import *

agents = agent_data()
business_info = business_data()
unfified_payment = transactions()
class exchange_and_government_data:
    def __init__(self):
         self.global_bank_money = np.float32(0)
         self.total_transactions = np.float32(0)
         self.ubi_bank_money = np.float32(10000)
         self.amt_to_be_reduced = np.float32(0)
         self.base_price = np.float32(100)

    def government_tick(self,agents,business_info): 
         self.newly_active_mask = agents.business_starts_successfully
         self.new_biz_count = np.sum(self.newly_active_mask)
         capital_for_businesses = self.global_bank_money*seed_capital_ratio
         if (self.new_biz_count > 0 )and (self.global_bank_money > 0):
             seed_capital = np.float32(capital_for_businesses / self.new_biz_count)
             business_info.money[self.newly_active_mask] += seed_capital
             self.global_bank_money -= np.float32(seed_capital_ratio*self.global_bank_money)
         self.taxable_mask = (agents.employed)&(agents.alive)&(agents.working_age_mask)
         self.taxable_amt = tax_ratio*(agents.agents_wages[self.taxable_mask])
         agents.money[self.taxable_mask] -= self.taxable_amt
         self.ubi_bank_money += np.sum(self.taxable_amt)
         self.agents_need_ubi_mask = (~agents.employed)&(agents.alive)&(agents.food_stock < 2.1)
         self.agents_need_ubi_count = np.sum(self.agents_need_ubi_mask)
         if self.agents_need_ubi_count > 0:
            updated_items_to_be_sold = np.copy(business_info.inventory[business_info.sector1_mask])
            sorted_items_to_be_sold = updated_items_to_be_sold[business_info.sorted_selling_price_id[business_info.sector1_mask]]
            self.sorted_government_grain_market = np.repeat(business_info.sorted_selling_price_id[business_info.sector1_mask],sorted_items_to_be_sold[business_info.sector1_mask])
            self.sorted_selling_price_government_grain = np.repeat(business_info.selling_price[business_info.sorted_selling_price],sorted_items_to_be_sold)
            if (self.agents_need_ubi_count>0) and (len(self.sorted_government_grain_market)>0):
                cumsum_selling_price = np.cumsum(self.sorted_selling_price_government_grain)
                amt_of_grain_that_can_be_brought = np.sum(self.ubi_bank_money > cumsum_selling_price)
                if amt_of_grain_that_can_be_brought > 0:
                    viable_count_grain_market = min(amt_of_grain_that_can_be_brought, self.agents_need_ubi_count)
                    rations_id = agents.id[self.agents_need_ubi_mask]
                    viable_rations_id = rations_id[:viable_count_grain_market]
                    viable_market = self.sorted_government_grain_market[:viable_count_grain_market]
                    viable_prices = self.sorted_selling_price_government_grain[:viable_count_grain_market]
                    agents.food_stock[viable_rations_id] += 1
                    np.add.at(business_info.money[business_info.sector1_mask], viable_market, viable_prices)
                    np.add.at(business_info.daily_revenue[business_info.sector1_mask], viable_market, viable_prices)
                    np.add.at(business_info.inventory[business_info.sector1_mask], viable_market, -1)
                    np.add.at(business_info.items_sold[business_info.sector1_mask], viable_market, 1)
                    self.amt_to_be_reduced = np.sum(viable_prices)
                    self.ubi_bank_money -= self.amt_to_be_reduce

         self.net_population_change = np.float32(agents.current_population_count - agents.previous_population)
         if self.net_population_change > 0:
             money_per_capita_initial = 10*agents.mean_price
             self.global_bank_money += np.float32((1)*(self.net_population_change*money_per_capita_initial))
         self.total_tax_collections = np.sum(self.taxable_amt)
         self.transfer_between_banks_trigger_potentially = (self.total_tax_collections > self.amt_to_be_reduced)|(self.ubi_bank_money < starting_alive_money)
         self.transfer_amt_needed_for_ubi_bank = self.amt_to_be_reduced - self.total_tax_collections
         self.transfer_between_banks_trigger = (self.transfer_between_banks_trigger_potentially)&(self.global_bank_money > self.transfer_amt_needed_for_ubi_bank)
         if self.transfer_between_banks_trigger:
             self.global_bank_money -= self.transfer_amt_needed_for_ubi_bank
             self.ubi_bank_money += self.transfer_amt_needed_for_ubi_bank
    def tick(self,agents,business_info,unified_payments):
        # order is
        #customers,retailer,potential_customers_mask,retailer_mask,market,sector_id,demand,demand_money,goods_or_service_to_be_recieved


        #agro_tick
        unified_payments.template_tick(agents,business_info,
                                       (agents.food_stock < 5)&(agents.alive),business_info.sector1_mask,business_info.agricultural_market,1,
                                       np.sum(agents.money_spent_on_food),agents.food_stock)


