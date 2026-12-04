from __future__ import annotations
import numpy as np
from parameters import *
from agents import *
from firing_logic_rehaul import process_firings_rust

class business_data:
    def __init__(self):
        #business sectors are
        #0 = inactive
        #1 = agriculture
        #2 = tech
        #3 = secondary goods and services
        self.business_sector = np.zeros(no_of_businesses,dtype = np.int32)
        self.business_type = np.zeros(no_of_businesses,dtype = np.int32)
        #business types are
        #0 = inactive
        #1 = business_to_customer
        #2 = business_to_business
        self.money = np.full(no_of_businesses,1000,dtype=np.float32)
        self.id = np.arange(no_of_businesses,dtype=np.int32)
        self.business_is_active = np.zeros(no_of_businesses, dtype=bool)
        self.business_owner = np.full(no_of_businesses,-1,dtype=np.int32)
        self.selling_price = np.full(no_of_businesses,10, dtype=np.float32)
        self.inventory = np.zeros(no_of_businesses,dtype=np.int32)
        self.items_produced_raw = np.zeros(no_of_businesses,dtype=np.float32)
        self.target_no_of_ppl_to_hire = np.zeros(no_of_businesses,dtype=np.int32)
        self.items_sold = np.zeros(no_of_businesses,dtype=np.int32)
        self.items_to_be_sold = np.zeros(no_of_businesses,dtype=np.int32)
        self.items_not_sold = np.zeros(no_of_businesses,dtype=np.int32)
        self.no_of_employees = np.zeros(no_of_businesses,dtype=np.int32)
        self.tech_units_brought = np.zeros(no_of_businesses,dtype=bool)
        self.daily_revenue = np.zeros(no_of_businesses,dtype=np.float32)
        self.global_market = np.array([], dtype=np.int32)
        self.money_assigned_to_tech = np.zeros(no_of_businesses,dtype=np.float32)
        self.no_of_fires_raw = np.zeros(no_of_businesses,dtype=np.float32)
        self.no_of_fires = np.zeros(no_of_businesses,dtype=np.int32)
        self.sector1_mask = np.zeros(no_of_businesses, dtype=bool)
        self.sector2_mask = np.zeros(no_of_businesses, dtype=bool)
        self.sector3_mask = np.zeros(no_of_businesses, dtype=bool)
        self.agricultural_market = np.zeros(10,dtype=np.int32)
        self.b2b_tech_market = np.zeros(10,dtype=np.int32)
        self.sgas_market = np.zeros(10,dtype=np.int32)
        self.tech_research_maintenance_ratio = rng.random(no_of_businesses,dtype = np.float32)
        self.tech_production_boost = np.full(no_of_businesses,2.005,dtype = np.float32)
        self.maintenance_scale = np.zeros(no_of_businesses,dtype = np.float32)
        self.research_scale = np.zeros(no_of_businesses,dtype = np.float32)
        self.productivity_increase = np.zeros(no_of_businesses,dtype = np.float32)
        self.revenue_share = np.full(no_of_businesses,0.01,dtype = np.float32)
        self.revenue_share_to_tech = np.random.random(size=no_of_businesses)
        self.money_to_be_subtracted_from_business = np.zeros(no_of_businesses,dtype = np.float32)
        self.profits = np.zeros(no_of_businesses,dtype = np.float32)
    def market(self,sorted_id,items_to_be_sold,sector_id,business_sectors):
        sorted_items_to_be_sold = items_to_be_sold[sorted_id]
        sorted_sectors = business_sectors[sorted_id]
        sector_mask = (sorted_sectors == sector_id)
        sorted_id_sector_specific = sorted_id[sector_mask]
        sorted_items_to_be_sold_sector_specific = sorted_items_to_be_sold[sector_mask]
        if np.sum(sorted_items_to_be_sold_sector_specific) >= no_of_businesses:
            cutoff_index_calculation = np.cumsum(sorted_items_to_be_sold_sector_specific)
            cutoff_indexes = cutoff_index_calculation <= no_of_businesses
            adjusted_sorted_id= sorted_id_sector_specific[cutoff_indexes]
            adjusted_items_to_be_sold  = sorted_items_to_be_sold_sector_specific[cutoff_indexes]
            market = np.repeat(adjusted_sorted_id,adjusted_items_to_be_sold)
        else:
            market = np.repeat(sorted_id_sector_specific,sorted_items_to_be_sold_sector_specific)
        return market

        market = np.repeat(self.sorted_selling_price_id,self.sorted_items_to_be_sold)
    def tick(self, agents):
        self.business_needs_money = (self.money == 0)
        self.business_is_active[agents.business_starts_successfully] = True
        self.business_sector[agents.business_starts_successfully] = agents.business_sector_started[agents.business_starts_successfully]
        self.tech_research_boost = np.random.normal(loc = 0.001,scale = 0.001,size = no_of_businesses)
        self.profits.fill(0)
        self.daily_revenue.fill(0)
        self.money_to_be_subtracted_from_business.fill(0)

        # sectors masking
        self.sector1_mask = (self.business_sector == 1)
        self.sector2_mask = (self.business_sector == 2)
        self.sector3_mask = (self.business_sector == 3)

        self.business_type[self.sector1_mask] = 1
        self.business_type[self.sector3_mask] = 1
        self.sold_out_mask = (self.money > 0)&(self.business_is_active)&(self.items_sold == self.items_to_be_sold)&(self.items_to_be_sold>0)
        self.new_biz_mask = (self.items_to_be_sold == 0)
        self.businesses_who_want_to_hire_mask = (
         self.business_is_active & 
         (self.new_biz_mask | self.sold_out_mask) & 
         (self.money > 0)
         )

        #hiring here
        self.hire_mask = (agents.alive)&(~agents.employed)
        self.valid_ids = agents.id[self.hire_mask]
        self.valid_ids = rng.permutation(self.valid_ids)
        #can change hiring logic here if needed
        self.target_no_of_ppl_to_hire[(self.businesses_who_want_to_hire_mask) & (self.sector1_mask)] = np.int32(np.ceil((1/5)*self.no_of_employees[(self.businesses_who_want_to_hire_mask) & (self.sector1_mask)]))
        self.target_no_of_ppl_to_hire[(self.businesses_who_want_to_hire_mask) & (self.sector2_mask)] = np.int32(np.ceil((1/20)*self.no_of_employees[(self.businesses_who_want_to_hire_mask) & (self.sector2_mask)]))
        self.target_no_of_ppl_to_hire[(self.businesses_who_want_to_hire_mask) & (self.sector3_mask)] = np.int32(np.ceil((1/10)*self.no_of_employees[(self.businesses_who_want_to_hire_mask) & (self.sector3_mask)]))
        self.target_no_of_ppl_to_hire[self.businesses_who_want_to_hire_mask] = np.maximum(1,self.target_no_of_ppl_to_hire[self.businesses_who_want_to_hire_mask])
        self.target_no_of_ppl_to_hire = np.maximum(0, np.int32(np.nan_to_num(self.target_no_of_ppl_to_hire, nan=0.0)))
        np.minimum(self.target_no_of_ppl_to_hire,len(self.valid_ids),out=self.target_no_of_ppl_to_hire)
        self.business_ids_who_hired_agents= np.repeat(self.id,self.target_no_of_ppl_to_hire)
        self.assigned_workers = self.valid_ids[:len(self.business_ids_who_hired_agents)]
        self.business_ids_who_hired_agents = rng.permutation(self.business_ids_who_hired_agents)
        self.business_ids_who_hired_agents = self.business_ids_who_hired_agents[:len(self.assigned_workers)]
        agents.employer_id[self.assigned_workers] = self.business_ids_who_hired_agents
        agents.employed[self.assigned_workers] = True
        agents.sector_employed_in[self.assigned_workers] = self.business_sector[agents.employer_id[self.assigned_workers]]


        agents.individual_wages[agents.employed] =  (agents.minimum_wages[agents.employed])
        self.money_to_be_subtracted_from_business = np.bincount(agents.employer_id[agents.employed], weights= agents.minimum_wages[agents.employed], minlength=no_of_businesses)[:no_of_businesses]
        self.businesses_who_gonna_explode = self.id[(self.money_to_be_subtracted_from_business>self.money)]
        self.workers_to_fire_mask = np.isin(agents.employer_id, self.businesses_who_gonna_explode)
        self.businesses_who_gonna_explode_mask = (self.money_to_be_subtracted_from_business>self.money)
        if np.sum(self.businesses_who_gonna_explode_mask) > 0:
            self.no_of_fires_raw[self.businesses_who_gonna_explode_mask] = np.float32((self.money_to_be_subtracted_from_business[self.businesses_who_gonna_explode_mask] - self.money[self.businesses_who_gonna_explode_mask])/np.mean(agents.individual_wages[agents.employed]))
            self.no_of_fires[self.businesses_who_gonna_explode_mask] = np.int32(np.ceil(self.no_of_fires_raw[self.businesses_who_gonna_explode_mask]))
            process_firings_rust(agents.employer_id,self.businesses_who_gonna_explode.tolist(),self.no_of_fires.tolist(),unemployed_id)
        unemployed_mask = (agents.employer_id == unemployed_id)
        agents.employed[unemployed_mask] = False
        self.no_of_employees = np.bincount(agents.employer_id,minlength=no_of_businesses+1)
        self.no_of_employees = self.no_of_employees[:no_of_businesses]
        self.business_with_no_employees = (self.no_of_employees == 0)
        self.business_is_active[self.business_with_no_employees] = False
        self.dead_mask = (self.money <= 0)
        self.business_is_active[self.dead_mask] = False
        self.no_of_employees[self.dead_mask] = 0
        self.money_to_be_subtracted_from_business = np.bincount(agents.employer_id[agents.employed], weights= agents.minimum_wages[agents.employed], minlength=no_of_businesses)[:no_of_businesses]
        agents.individual_wages.fill(0)
        agents.individual_wages[agents.employed] = (agents.minimum_wages[agents.employed]) 
        agents.money[agents.employed] += agents.individual_wages[agents.employed]
        self.items_produced_raw = np.bincount(agents.employer_id[agents.employed],weights=agents.items_produced_per_agent[agents.employed],minlength=no_of_businesses)[:no_of_businesses].astype(np.float32)
        self.maintenance_scale[self.sector2_mask] *= self.tech_research_maintenance_ratio[self.sector2_mask]*self.items_produced_raw[self.sector2_mask]
        self.research_scale[self.sector2_mask] = np.float32(self.items_produced_raw[self.sector2_mask] - self.maintenance_scale[self.sector2_mask])

        self.items_produced = np.maximum(0, np.int32(np.ceil(self.items_produced_raw)))
        self.production_cost_per_item = np.where(

            self.items_produced > 0,
            self.money_to_be_subtracted_from_business / self.items_produced,
            0.0
        ).astype(np.float32)
        self.production_cost_per_item = np.nan_to_num(self.production_cost_per_item, nan=0.0)
        self.money -= self.money_to_be_subtracted_from_business
        self.inventory += self.items_produced
        self.inventory = np.maximum(0, self.inventory)
        self.items_to_be_sold = np.copy(self.inventory)
        self.velocity_ratio = np.float32(self.items_sold / (self.items_not_sold + 1))
        target_markup = k * (self.velocity_ratio - 1.0)


        self.profit_margin = np.clip(target_markup, -1 ,1) 


        self.selling_price = self.production_cost_per_item * (1.0 + self.profit_margin)
        self.selling_price = np.maximum(1.0, self.selling_price).astype(np.float32)


        ##tech sector's logic here
        avg_money_of_active_businesses_mask = (~self.sector2_mask)&(self.business_is_active)
        avg_revenue = np.mean(self.daily_revenue[avg_money_of_active_businesses_mask],dtype = np.float32)
        self.productivity_increase[self.sector2_mask] = (self.tech_research_boost[self.sector2_mask]*
        (self.research_scale[self.sector2_mask]))
        np.clip(self.productivity_increase,-0.2,100,out = self.productivity_increase)
        np.clip(self.tech_production_boost,1,10,out = self.tech_production_boost)
        self.tech_production_boost[self.sector2_mask] += self.productivity_increase[self.sector2_mask]
        self.items_produced_raw[self.sector2_mask] = self.maintenance_scale[self.sector2_mask]*self.tech_production_boost[self.sector2_mask]
        self.revenue_share[self.sector2_mask] = 0.5*(self.items_sold[self.sector2_mask]/(self.items_not_sold[self.sector2_mask]+1))
        self.production_boost_benchmark = (avg_revenue*self.tech_production_boost) - (avg_revenue*self.revenue_share)
        sorted_ids_desc = np.argsort(self.production_boost_benchmark)[::-1]


        #market logic here
        self.sorted_ids = np.argsort(self.selling_price)
        self.agricultural_market = self.market(self.sorted_ids,self.items_to_be_sold,1,self.business_sector)
        self.b2b_tech_market = self.market(sorted_ids_desc,self.items_to_be_sold,2,self.business_sector)
        self.sgas_market = self.market(self.sorted_ids,self.items_to_be_sold,3,self.business_sector)
        self.profits = np.float32(self.daily_revenue - self.money_to_be_subtracted_from_business)
        self.money_assigned_to_tech[~self.sector2_mask] = np.maximum(0.0, np.float32(self.revenue_share_to_tech[~self.sector2_mask] * self.daily_revenue[~self.sector2_mask]))