import pygame

class InfiniteUpgrade:
    def __init__(self, base_cost, growth, base_bonus, bonus_step, base_charge, charge_growth):
        self.base_cost = base_cost
        self.growth = growth
        self.base_bonus = base_bonus
        self.bonus_step = bonus_step
        self.base_charge = base_charge
        self.charge_growth = charge_growth

    def cost(self, level):
        return round(self.base_cost * (self.growth ** level), 1)

    def bonus(self, level):
        return self.base_bonus + level * self.bonus_step
    
    def charge(self, level):
        return round(self.base_charge * (self.charge_growth ** level), 1) 

class EconomyConfig:
    MEAT_LOTS = [
        {"qty": 5, "price": 5},
        {"qty": 10, "price": 9},
        {"qty": 15, "price": 12},
    ]

    STORAGE_UPGRADE = InfiniteUpgrade(
        base_cost=60,
        growth=1.35,

        base_bonus=20,
        bonus_step=10,

        base_charge=20,
        charge_growth=1.2
    )

    CAPACITY_UPGRADE = InfiniteUpgrade(
        base_cost=80,
        growth=1.4,

        base_bonus=5,
        bonus_step=2,

        base_charge=30,
        charge_growth=1.1
    )


    MARKETING_COST = 40
    TAX_RATE = 0.25

class Button:
    def __init__(self, rect, label):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.selected = False

    def draw(self, screen, font, active=True, cost=None):
        color = (160, 160, 160) if not self.selected else (200, 200, 200)
        color = (90, 90, 90) if not active else color
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        txt = self.label + (f" {cost} €" if cost is not None else "")
        txt_render = font.render(txt, True, (20, 20, 20))
        screen.blit(txt_render, txt_render.get_rect(center=self.rect.center))

    def clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and self.rect.collidepoint(event.pos)
    
    def onFocus(self):
        mouse_pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_pos):
            self.selected = True
        else:
            self.selected = False


class MorningScreen:
    def __init__(self):
        self.font_title = pygame.font.SysFont("Arial", 36, bold=True)
        self.font = pygame.font.SysFont("Arial", 22)

        self.meat_buttons = []
        self.storage_btn = Button((520, 260, 230, 45), "Améliorer stockage")
        self.capacity_btn = Button((520, 330, 230, 45), "Améliorer capacité")
        self.marketing_btn = Button((50, 450, 260, 45), "Acheter pub")
        self.price_plus = Button((520, 430, 45, 45), "+")
        self.price_minus = Button((580, 430, 45, 45), "-")
        self.start_btn = Button((520, 500, 230, 50), "Ouvrir kebab")

        self.error = ""
        self.start_day = False

        y = 260
        for lot in EconomyConfig.MEAT_LOTS:
            self.meat_buttons.append(
                Button((50, y, 260, 45), f"+{lot['qty']} / {lot['price']}€")
            )
            y += 60

    def draw_text(self, screen, txt, pos, color=(220, 220, 220)):
        screen.blit(self.font.render(txt, True, color), pos)

    def draw(self, screen, game_data, report):
        screen.fill((18, 18, 18))

        self.draw_text(screen, f"Bilan du jour : {report.day}", (40, 20))
        self.draw_text(
            screen,
            f"Ventes : {report.sold} | Revenus : {report.income}€",
            (40, 60),
            (0, 180, 0),
        )
        self.draw_text(
            screen,
            f"Pertes : {report.lost} | Charges : {report.external_costs}€",
            (40, 90),
            (180, 80, 80),
        )
        self.draw_text(
            screen,
            f"Bénéfice : {report.benefit} | Impôt sur le bénéfice : {report.taxes}",
            (40, 120),
            (80, 140, 200),
        )

        self.draw_text(
            screen,
            f"Trésorerie : {game_data.money}€ | Stock : {game_data.stock} / {game_data.max_stock} | Capacité d'accueil : {game_data.max_capacity}",
            (40, 170),
        )

        for btn in self.meat_buttons:
            btn.draw(screen, self.font)

        storage_lvl = game_data.storage_level
        capacity_lvl = game_data.capacity_level

        self.storage_btn.draw(
            screen,
            self.font,
            EconomyConfig.STORAGE_UPGRADE.cost(storage_lvl) < game_data.money,
            round(EconomyConfig.STORAGE_UPGRADE.cost(storage_lvl), 1)
        )
        self.capacity_btn.draw(
            screen,
            self.font,
            EconomyConfig.CAPACITY_UPGRADE.cost(capacity_lvl) < game_data.money,
            round(EconomyConfig.CAPACITY_UPGRADE.cost(capacity_lvl), 1)
        )

        self.draw_text(screen, f"Prix du kebab : {game_data.kebab_price}", (520, 395))
        self.price_plus.draw(screen, self.font)
        self.price_minus.draw(screen, self.font)

        label = "Pub active" if game_data.marketing_active else f"Acheter pub ({EconomyConfig.MARKETING_COST}€)"
        self.marketing_btn.label = label
        self.marketing_btn.draw(screen, self.font, not game_data.marketing_active)

        self.start_btn.draw(screen, self.font)

        if self.error:
            self.draw_text(screen, self.error, (40, 520), (200, 60, 60))

    def apply_storage_upgrade(self, game_data):
        lvl = game_data.storage_level
        cost = EconomyConfig.STORAGE_UPGRADE.cost(lvl)
        if game_data.money < cost:
            return 0
        
        game_data.money -= cost
        game_data.max_stock = EconomyConfig.STORAGE_UPGRADE.bonus(lvl + 1)
        game_data.storage_level += 1
        return cost
    
    def apply_capacity_upgrade(self, game_data):
        lvl = game_data.capacity_level
        cost = EconomyConfig.CAPACITY_UPGRADE.cost(lvl)
        if game_data.money < cost:
            return 0
        
        game_data.money -= cost
        game_data.max_capacity = EconomyConfig.CAPACITY_UPGRADE.bonus(lvl + 1)
        game_data.capacity_level += 1
        return cost


    def handle_event(self, event, game_data, daily_report):
        self.error = "Achetez de la viande ! " if game_data.stock == 0 else ""
        money_spent = 0

        for i, btn in enumerate(self.meat_buttons):
            btn.onFocus()
            lot = EconomyConfig.MEAT_LOTS[i]
            if btn.clicked(event):
                if game_data.money < lot["price"]:
                    self.error = "Fonds insuffisants"
                elif game_data.stock + lot["qty"] > game_data.max_stock:
                    self.error = "Stock max atteint"
                else:
                    daily_report.add_kebab(lot["qty"])
                    money_spent += lot["price"]
                    game_data.money -= lot["price"]
                    game_data.stock += lot["qty"]

        self.storage_btn.onFocus()
        if self.storage_btn.clicked(event):
            money_spent += self.apply_storage_upgrade(game_data)

        self.capacity_btn.onFocus()
        if self.capacity_btn.clicked(event):
            money_spent += self.apply_capacity_upgrade(game_data)

        self.marketing_btn.onFocus()
        if self.marketing_btn.clicked(event) and not game_data.marketing_active:
            if game_data.money >= EconomyConfig.MARKETING_COST:
                money_spent += EconomyConfig.MARKETING_COST
                game_data.money -= EconomyConfig.MARKETING_COST
                game_data.marketing_active = True

        self.price_plus.onFocus()
        if self.price_plus.clicked(event):
            game_data.kebab_price += 0.5

        self.price_minus.onFocus()
        if self.price_minus.clicked(event):
            game_data.kebab_price = max(0, game_data.kebab_price - 0.5)

        self.start_btn.onFocus()
        if self.start_btn.clicked(event) and game_data.stock != 0:
            self.start_day = True

        return money_spent
