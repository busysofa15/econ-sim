from __future__ import annotations
import numpy as np
from agents import *
from general_business_sector import *
from parameters import *
from transactions import *

class exchange_and_government_data:
    def __init__(self):
         self.global_bank_money = np.float32(1000000)
         self.total_transactions = np.float32(0)
         self.ubi_bank_money = np.float32(1000000)
         self.amt_to_be_reduced = np.float32(0)
         self.base_price = np.float32(10)

    def government_tick(self,agents,business_info): 
         self.newly_active_mask = agents.business_starts_successfully
         self.new_biz_count = np.sum(self.newly_active_mask)
         capital_for_businesses = self.global_bank_money*seed_capital_ratio
         if (self.new_biz_count > 0 )and (self.global_bank_money > 0):
             seed_capital = np.float32(capital_for_businesses / self.new_biz_count)
             business_info.money[self.newly_active_mask] += seed_capital
             self.global_bank_money -= np.float32(seed_capital_ratio*self.global_bank_money)
         self.taxable_mask = (agents.employed)&(agents.alive)&(agents.working_age_mask)
         self.taxable_amt = tax_ratio*(agents.individual_wages[self.taxable_mask])
         agents.money[self.taxable_mask] -= self.taxable_amt
         self.ubi_bank_money += np.sum(self.taxable_amt)
         self.agents_need_ubi_mask = (~agents.employed)&(agents.alive)&(agents.food_stock < 2.1)
         self.agents_need_ubi_count = np.sum(self.agents_need_ubi_mask)
         self.taxable_companies = (business_info.profits > 10)&(business_info.business_is_active)
         business_info.money[self.taxable_companies] -= tax_ratio_companies*business_info.profits[self.taxable_companies]
         self.global_bank_money += np.sum(tax_ratio_companies*business_info.profits[self.taxable_companies])
         if self.agents_need_ubi_count > 0:
            sector1_ids = business_info.id[business_info.sector1_mask]
            sector1_order = sector1_ids[np.argsort(business_info.selling_price[sector1_ids])]
            sector1_inv = business_info.inventory[sector1_order]
            self.sorted_government_grain_market = np.repeat(sector1_order, sector1_inv)
            self.sorted_selling_price_government_grain = np.repeat(business_info.selling_price[sector1_order], sector1_inv)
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
                    np.add.at(business_info.money, viable_market, viable_prices)
                    np.add.at(business_info.daily_revenue, viable_market, viable_prices)
                    np.add.at(business_info.inventory, viable_market, -1)
                    np.add.at(business_info.items_sold, viable_market, 1)
                    self.amt_to_be_reduced = np.sum(viable_prices)
                    self.ubi_bank_money -= self.amt_to_be_reduced

         self.net_population_change = np.float32(agents.current_population_count - agents.previous_population)
         #if self.net_population_change > 0:
             #money_per_capita_initial = 10*agents.mean_price
             #self.global_bank_money += np.float32((1)*(self.net_population_change*money_per_capita_initial))
         self.total_tax_collections = np.sum(self.taxable_amt)
         self.transfer_between_banks_trigger_potentially = (self.total_tax_collections > self.amt_to_be_reduced)|(self.ubi_bank_money < starting_alive_money)
         self.transfer_amt_needed_for_ubi_bank = self.amt_to_be_reduced - self.total_tax_collections
         self.transfer_between_banks_trigger = (self.transfer_between_banks_trigger_potentially)&(self.global_bank_money > self.transfer_amt_needed_for_ubi_bank)
         if self.transfer_between_banks_trigger:
             self.global_bank_money -= self.transfer_amt_needed_for_ubi_bank
             self.ubi_bank_money += self.transfer_amt_needed_for_ubi_bank
    def tick(self,agents,business_info,unified_payment):
        # order is
        #customers,retailer,potential_customers_mask,retailer_mask,market,sector_id,demand,goods_or_service_to_be_recieved


        #agro_tick
        unified_payment.template_tick(agents,business_info,
                                       (agents.food_stock < 30*metabolism)&(agents.alive),business_info.sector1_mask,business_info.agricultural_market,1,
                                       np.sum(agents.food_funds),agents.food_funds,agents.food_stock)

        #sgas tick
        unified_payment.template_tick(agents,business_info,
                                       (agents.secondary_services_and_goods_items < 5)&(agents.alive),business_info.sector3_mask,business_info.sgas_market,3,
                                       np.sum(agents.money_spending_on_secondary_services_and_goods),agents.money_spending_on_secondary_services_and_goods,agents.secondary_services_and_goods_items)

        #tech_tick
        unified_payment.tick_tech(business_info,business_info,(~business_info.sector2_mask)&(business_info.business_is_active),(business_info.sector2_mask),business_info.b2b_tech_market,2,np.sum(business_info.money_assigned_to_tech),business_info.money_assigned_to_tech)


