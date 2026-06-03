from player import CarryState

class GameSession:
    def __init__(self):

        self.money = 250
        self.stock = 0
        self.max_stock = 20
        self.max_capacity = 5
        
        self.kebab_price = 7.0
        self.reference_price = 7.0
        self.storage_level = 0
        self.capacity_level = 0
      
        self.reputation = 0 
        
        self.marketing_active = False
        self.marketing_streak = 0

        self.broche_max = 6
        self.broche_meat = 0
        self.broche_cook_time = 6.0
        self.broche_timer = 0.0
        self.broche_cooked = False

        self.assembly_time = 2.0
        self.assembly_timer = 0.0

    
    def update(self, dt):
        self._update_broche(dt)
        self.reputation = max(-100, min(100, self.reputation))

    def _update_broche(self, dt):
        if self.broche_meat > 0 and not self.broche_cooked:
            self.broche_timer += dt
            if self.broche_timer >= self.broche_cook_time:
                self.broche_cooked = True

    def apply_marketing_effect(self):
        if self.marketing_active:
            self.marketing_streak += 1

            if self.marketing_streak > 2:
                self.reputation -= 15

            else:
                self.reputation += 20
        else:
            self.marketing_streak = 0

    def client_lost(self, reason):
        if reason == "patience":
            self.reputation -= 5

    def interact_frigo(self, player, left=True):
        if left:
            if player.carry == CarryState.EMPTY or player.carry == CarryState.RAW_MEAT:
                if self.stock > 0 and player.carry_count < 10:
                    self.stock -= 1
                    player.carry = CarryState.RAW_MEAT
                    player.carry_count += 1
        else:
            if player.carry == CarryState.RAW_MEAT and player.carry_count > 0:
                player.carry_count -= 1
                self.stock += 1
                if player.carry_count == 0:
                    player.carry = CarryState.EMPTY


    def interact_broche(self, player):
        if player.carry == CarryState.RAW_MEAT and player.carry_count > 0 and self.broche_meat == 0:
            self.broche_meat = min(player.carry_count, self.broche_max)
            self.broche_timer = 0
            self.broche_cooked = False
            player.carry_count -= self.broche_meat
            if player.carry_count == 0:
                player.carry = CarryState.EMPTY

        elif player.carry == CarryState.EMPTY and self.broche_cooked and self.broche_meat > 0:
            player.carry = CarryState.COOKED_MEAT
            player.carry_count = 1
            self.broche_meat -= 1
            if self.broche_meat == 0:
                self.broche_cooked = False
                self.broche_timer = 0


    def interact_pain(self, player, dt):
        if player.carry == CarryState.COOKED_MEAT:
            self.assembly_timer += dt
            if self.assembly_timer >= self.assembly_time:
                player.carry = CarryState.KEBAB
                self.assembly_timer = 0
        else:
            self.assembly_timer = 0

    def interact_client(self, player, file_attente, daily_report):
        client = file_attente.get_first_client()
        
        if player.carry == CarryState.KEBAB and client:
            ratio_patience = client.wait_timer / client.max_patience
            
            if ratio_patience < 0.3:
                self.reputation += 3
            elif ratio_patience > 0.8:
                self.reputation -= 2
            else:
                self.reputation += 1
            
            price_diff = self.reference_price - self.kebab_price
            if price_diff >= 1.0: 
                self.reputation += price_diff*2
            elif price_diff <= -0.5: 
                self.reputation += price_diff
                if price_diff <= -3.0:
                    self.reputation += price_diff*3
            
            if price_diff < 10:
                file_attente.servir_client()
                player.carry = CarryState.EMPTY
                self.money += self.kebab_price
                daily_report.sold += 1

            else:
                file_attente.client_quitte(client)
