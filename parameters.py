import numpy as np
##for predefined array

#add land plots , also add central banks and loans and debt, government bonds and land properties
no_of_agents = 10000
no_of_businesses = no_of_agents
no_of_tech_businesses = no_of_agents
starting_alive_agents = 5000
starting_alive_money = 1000
inventory_storage = 20
no_of_inventory_buildings_available = 100

metabolism = 0.7
secondary_goods_and_services_rot = 0.9
starting_food = 30
tax_ratio = 0.2
age_step = 1/2
opportunity_multiplier = 0.05

tax_ratio_companies = 0.0
seed_capital_ratio = 1.0
rot_percentage = 0.1
rot_ratio = (1-rot_percentage)
NUM_DAYS = 200
STEP = 1
unemployed_id = np.int32(no_of_businesses)
##SENSITIVITY TO INVENTORY_CHANGES
k = 1.5
rng = np.random.default_rng()