# economy.py
import time

class Economy:
    def __init__(self):
        self.money = 200.0  # Increased starting money for building
        self.wood = 0.0
        self.wheat = 0.0
        self.gold = 0.0
        
        self.base_money_rate = 5.0  # Base income per second
        
    def update(self, dt, buildings):
        # 1. Calculate dynamic rates based on buildings
        money_rate = self.base_money_rate
        wood_rate = 0.0
        wheat_rate = 0.0
        gold_rate = 0.0
        
        for building in buildings:
            if building.type == "market":
                money_rate += 3.0  # Market Stall boosts money income
            elif building.type == "lumberjack":
                wood_rate += 1.0   # Lumberjack generates Wood
            elif building.type == "farm":
                wheat_rate += 1.0  # Farm generates Wheat
            elif building.type == "mine":
                gold_rate += 0.5   # Mine generates Gold
        
        # 2. Update resource totals
        self.money += money_rate * dt
        self.wood += wood_rate * dt
        self.wheat += wheat_rate * dt
        self.gold += gold_rate * dt
    
    def can_afford(self, cost, resource='money'):
        if resource == 'money':
            return self.money >= cost
        elif resource == 'wood':
            return self.wood >= cost
        # ... add checks for other resources if needed for spending
        return False
    
    def spend(self, cost, resource='money'):
        if self.can_afford(cost, resource):
            if resource == 'money':
                self.money -= cost
            # ... handle other resource spending if necessary
            return True
        return False