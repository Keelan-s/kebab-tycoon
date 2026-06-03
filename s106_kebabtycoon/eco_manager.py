from morning_manager import EconomyConfig

class DailyReport:
    def __init__(self):
        self.day = 0
        self.sold = 0
        self.income = 0
        self.total_income = 0
        self.lost = 0
        self.external_costs = 0
        self.benefit = 0
        self.taxes = 0
        self.kebab_history = []
        self.money_spent = 0

    def new_day(self):
        self.day += 1
        self.sold = 0
        self.lost = 0

    def end_day(self, game_data):
        self.income = self.sold * game_data.kebab_price
        self.total_income += self.income
        self.external_costs = EconomyConfig.STORAGE_UPGRADE.charge(game_data.storage_level) + EconomyConfig.CAPACITY_UPGRADE.charge(game_data.capacity_level)
        self.benefit = self.income - (self.external_costs + self.money_spent)
        self.taxes = max(0, self.benefit * EconomyConfig.TAX_RATE)
        self.lost += self.lost_kebab(game_data)
        self.money_spent = 0
        game_data.money -= self.taxes + self.external_costs

    def lost_kebab(self, game_data):
        lost = 0
        used = self.sold + game_data.broche_meat

        while used > 0 and self.kebab_history:
            day, qty = self.kebab_history[0]

            if qty <= used:
                used -= qty
                self.kebab_history.pop(0)
            else:
                self.kebab_history[0][1] -= used
                used = 0

        lost += game_data.broche_meat

        fresh_kebab = []
        for day, qty in self.kebab_history:
            if self.day - day > 3:
                lost += qty
                game_data.stock -= qty
            else:
                fresh_kebab.append([day, qty])

        self.kebab_history = fresh_kebab
        return lost

    def add_kebab(self, qte):
        for entry in self.kebab_history:
            if entry[0] == self.day:
                entry[1] += qte
                return
        self.kebab_history.append([self.day, qte])



