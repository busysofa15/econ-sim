from __future__ import annotations
import numpy as np
from parameters import *
from general_business_sector import *
class agent_data:
    def __init__(self):
        self.id = np.arange(no_of_agents, dtype=np.int32)
        self.money = np.zeros(no_of_agents,dtype = np.float32)
        self.money[:starting_alive_agents] = np.float32(starting_alive_money)
        self.alive = np.zeros(no_of_agents, dtype=bool)
        self.alive[:starting_alive_agents] = True
        self.age = np.zeros(no_of_agents, dtype=np.float32)
        self.age[:starting_alive_agents] = np.float32(18)
        self.employed = np.zeros(no_of_agents, dtype=bool)
        self.sector_employed_in = np.zeros(no_of_agents,dtype = np.int32)
        self.employer_id = np.full(no_of_agents, unemployed_id, dtype=np.int32)
        self.secondary_services_and_goods_id = np.full(no_of_agents, unemployed_id, dtype=np.int32)
        self.spending_on_secondary_services_and_goods = np.random.normal(loc=0.7,scale=0.05, size=no_of_agents).astype(np.float32)
        self.spending_on_secondary_services_and_goods = np.clip(self.spending_on_secondary_services_and_goods,0,1)
        self.food_stock = rng.random(no_of_agents,dtype=np.float32)
        self.food_stock += starting_food
        self.business_spawning_probability_per_agent = np.empty(no_of_agents, dtype=np.float32)
        # METABOLISM CRUCIAALLL FEATUREEEE IN CASE U WANNA FW ECONOMY
        self.metabolism = metabolism
        self.productivity = np.empty(no_of_agents, dtype=np.float32)
        self.food_funds = np.empty(no_of_agents,dtype=np.float32)
        self.food_urgency = np.empty(no_of_agents,dtype=np.float32)
        self.business_starts_successfully = np.zeros(no_of_agents, dtype=bool)
        self.secondary_services_and_goods_businesses_spawned_successfully = np.zeros(no_of_agents,dtype=bool)
        self.items_produced_per_agent = np.empty(no_of_agents,dtype=np.float32)   
        self.penalty_ticks = np.zeros(no_of_agents,dtype=np.int32)
        self.mean_price = np.float32(0)
        self.minimum_wages_amt = np.float32(120)
        self.secondary_services_and_goods_items = np.zeros(no_of_agents,dtype=np.float32)
        self.talent = np.random.normal(loc=1,scale=0.2, size=no_of_agents).astype(np.float32)
        self.talent = np.clip(self.talent,0.2,2)
        self.productivity = np.random.normal(loc=1.2,scale=0.3,size=no_of_agents).astype(np.float32)
        self.owns_a_business = np.zeros(no_of_agents,dtype = bool)
        self.business_sector_started = np.zeros(no_of_agents,dtype = np.int32)
        self.type_of_business_started = np.zeros(no_of_agents,dtype = np.int32)
        self.working_age_mask = np.zeros(no_of_agents,dtype = bool)
        self.current_population_count = 0
        self.previous_population  = 0
        self.money_spending_on_secondary_services_and_goods  = np.zeros(no_of_agents,dtype = np.float32)
        self.individual_wages = np.zeros(no_of_agents,dtype = np.float32)
        self.money_to_be_transferred = np.zeros(no_of_agents,dtype = np.float32)
    def tick(self,transactions,business_info,sectors):
        self.business_rolls = rng.random(no_of_agents,dtype=np.float32)
        np.clip(self.business_rolls,0.0,1.0,out=self.business_rolls)
        self.alive_agents_mask = (self.alive == True)
        self.food_stock[self.alive_agents_mask] -= metabolism
        self.food_stock = np.maximum(0.0, self.food_stock)
        self.secondary_services_and_goods_items -= secondary_goods_and_services_rot
        self.secondary_services_and_goods_items = np.maximum(0,self.secondary_services_and_goods_items)
        self.working_age_mask = (self.age >= 18) & (self.age <= 65)
        self.business_starts_successfully.fill(False)
        #business spawning mechanism

        self.agro_biz_started = (transactions.opportunity[1]*opportunity_multiplier > self.business_rolls)&(~business_info.business_is_active)&(self.alive)&(self.working_age_mask)
        self.owns_a_business[self.agro_biz_started]= True
        self.business_rolls[self.agro_biz_started] = 2
        self.business_sector_started[self.agro_biz_started] = 1
        self.type_of_business_started[self.agro_biz_started] = 1
        self.techb2b_biz_started = (transactions.opportunity[2]*opportunity_multiplier > self.business_rolls)&(~business_info.business_is_active)&(self.alive)&(self.working_age_mask)
        self.owns_a_business[self.techb2b_biz_started] = True
        self.business_rolls[self.techb2b_biz_started] = 2
        self.type_of_business_started[self.techb2b_biz_started] = 2
        self.business_sector_started[self.techb2b_biz_started] = 2
        self.sgas_biz_started = (transactions.opportunity[3]*opportunity_multiplier > self.business_rolls)&(~business_info.business_is_active)&(self.alive)&(self.working_age_mask)
        self.owns_a_business[self.sgas_biz_started ] = True
        self.business_rolls[self.sgas_biz_started ] = 2
        self.business_sector_started[self.sgas_biz_started ] = 3
        self.type_of_business_started[self.sgas_biz_started] = 1
        biz_started_mask = ((self.alive)&(self.working_age_mask)
        &((self.agro_biz_started)|(self.techb2b_biz_started)|(self.sgas_biz_started)))
        self.business_starts_successfully[biz_started_mask] = True
        ##experimental_features
        self.previous_population = np.sum(self.alive)
        #######
        self.recent_starvations = np.sum((self.food_stock <= 0) & self.alive)
        self.dead_mask = (self.age>80 )|(self.food_stock <= 0)
        self.productivity = np.clip(self.productivity,0.1, 2.5)
        self.age[self.alive_agents_mask] += np.float32(age_step)
        self.alive[self.dead_mask] = False
        sectors.global_bank_money+= np.float32(np.sum(self.money[self.dead_mask]))
        self.money[self.dead_mask] = np.float32(0)
        self.employed[self.dead_mask] = False
        self.age[self.dead_mask] = np.float32(0)
        self.employer_id[self.dead_mask] = unemployed_id
        self.food_stock[self.dead_mask] = np.float32(1)
        active_mask = business_info.business_is_active & business_info.sector1_mask


        self.mean_price = np.mean(business_info.selling_price[active_mask]) if np.any(active_mask) else sectors.base_price
        self.minimum_wages_amt = np.float32(self.mean_price * metabolism * 1.1*self.talent)
        self.minimum_wages = np.full(no_of_agents,self.minimum_wages_amt,dtype = np.float32)
        self.minimum_wages = np.maximum(self.minimum_wages, 1.0)
        np.multiply(self.talent,self.productivity,out=self.items_produced_per_agent)
        np.subtract(30*metabolism, self.food_stock, dtype=np.float32, out=self.food_urgency)
        desperate_mask = (self.food_stock < 10*metabolism)
        self.food_funds = self.food_urgency*self.individual_wages
        self.food_funds[(~self.working_age_mask)] = np.mean(self.individual_wages[self.employed])*self.food_urgency[(~self.working_age_mask)]
        self.food_funds[desperate_mask] = np.float32(self.food_urgency[desperate_mask]*self.money[desperate_mask])
        self.money_spending_on_secondary_services_and_goods = ((self.individual_wages - (self.food_funds))*self.spending_on_secondary_services_and_goods)
        self.dead_slots = np.where(~self.alive)[0]


        if len(self.dead_slots) > 0:
            self.parent_mask = ((self.money > (np.float32(1*self.minimum_wages))) & (self.food_stock > 20*metabolism)
            &(self.penalty_ticks == 0)&(self.age> (18+(10/365)))&(self.age<50))
            self.potential_parents = np.where(self.parent_mask)[0]
            if len(self.potential_parents)>0:
                self.potential_parents = rng.permutation(self.potential_parents)
                self.no_of_births = min(len(self.potential_parents),len(self.dead_slots))
                self.chosen_parents = self.potential_parents[:self.no_of_births]
                self.assigned_slots = self.dead_slots[:self.no_of_births]
                self.alive[self.assigned_slots] = True
                self.age[self.assigned_slots] = np.float32(0.0)
                self.food_stock[self.assigned_slots] = np.float32(starting_food)
                self.employed[self.assigned_slots] = False
                self.employer_id[self.assigned_slots] = unemployed_id
                #self.money[self.assigned_slots] += np.float32(0.2*self.money[self.chosen_parents])
                #self.money[self.chosen_parents] -= np.float32(0.2*self.money[self.chosen_parents])
                # experimental
                #self.money[self.assigned_slots] += np.float32(10000)
                self.penalty_ticks[self.chosen_parents] = np.int32(18*(1/age_step))
        self.are_parents_mask = (self.penalty_ticks > 0)&(self.alive)
        self.penalty_ticks[self.are_parents_mask] -= np.int32(1)
        self.minimum_wages[self.are_parents_mask] *= np.float32(2.0)
        self.child_mask = (self.age<18)&(self.alive)
        self.child_id = self.id[self.child_mask]
        if (np.sum(self.child_mask)>0) and (np.sum(self.are_parents_mask)>0):
            self.possible_transfers = min(np.sum(self.child_mask),np.sum(self.are_parents_mask))
            self.child_id = rng.permutation(self.child_id)
            self.random_parent = rng.permutation(self.id[self.are_parents_mask])
            self.final_child_id = self.child_id[:self.possible_transfers]
            self.final_parent_id = self.random_parent[:self.possible_transfers]
            self.money_to_be_transferred[self.final_parent_id] = self.food_funds[self.final_child_id]
            self.money_to_be_transferred[self.final_parent_id] = np.maximum(0,self.money_to_be_transferred[self.final_parent_id])
            self.money_to_be_transferred[self.final_parent_id] = np.minimum(self.money[self.final_parent_id],self.money_to_be_transferred[self.final_parent_id])
            self.money[self.final_child_id] += self.money_to_be_transferred[self.final_parent_id]
            self.money[self.final_parent_id] -= self.money_to_be_transferred[self.final_parent_id]
        ##experimental_features
        self.current_population_count = np.sum(self.alive)
