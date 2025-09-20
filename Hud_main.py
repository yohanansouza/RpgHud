from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.core.window import Window
from kivy.uix.modalview import ModalView
from kivy.properties import ListProperty, DictProperty
from kivy.uix.label import Label
from kivy.uix.checkbox import CheckBox
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from functools import partial

Window.size = (1080, 2400)

# --- Popups ---
class SettingsPopup(ModalView): pass
class CoinSettingsPopup(ModalView): pass
class CoinNamePopup(ModalView): pass
class AddCoinNamePopup(ModalView): pass
class CoinRulePopup(ModalView): pass

# --- Layout Principal ---
class HudLayout(BoxLayout): pass

# --- Aplicativo Principal ---
class HudApp(App):
    coin_types = ListProperty([])
    coin_rules = ListProperty([])
    player_inventory = DictProperty({})
    _next_rule_id = 0

    def build(self):
        # Dados Iniciais
        self.coin_types = [
            {'name': 'Ouro', 'show_in_hud': True},
            {'name': 'Prata', 'show_in_hud': True},
            {'name': 'Cobre', 'show_in_hud': False}
        ]
        self.coin_rules = [
            {'id': 0, 'from_amount': 1, 'from_coin': 'Ouro', 'to_amount': 10, 'to_coin': 'Prata'}
        ]
        self._next_rule_id = 1
        self.player_inventory = {'Ouro': 10, 'Prata': 50, 'Cobre': 100}
        return HudLayout()

    def on_start(self):
        self.update_inventory_display()

    # --- Lógica de Inventário ---
    def change_inventory_count(self, coin_name, amount, *args):
        if coin_name in self.player_inventory:
            self.player_inventory[coin_name] = max(0, self.player_inventory[coin_name] + amount)
        self.update_inventory_display()

    def update_inventory_display(self):
        inventory_grid = self.root.ids.inventory_grid
        inventory_grid.clear_widgets()

        for coin in self.coin_types:
            if coin['show_in_hud']:
                coin_name = coin['name']
                quantity = self.player_inventory.get(coin_name, 0)

                inventory_grid.add_widget(Label(text=coin_name, font_size='18sp'))
                inventory_grid.add_widget(Label(text=str(quantity), font_size='18sp'))
                
                btn_layout = BoxLayout(spacing=5)
                plus_btn = Button(text='+')
                plus_btn.bind(on_press=partial(self.change_inventory_count, coin_name, 1))
                minus_btn = Button(text='-')
                minus_btn.bind(on_press=partial(self.change_inventory_count, coin_name, -1))
                btn_layout.add_widget(plus_btn)
                btn_layout.add_widget(minus_btn)
                inventory_grid.add_widget(btn_layout)

    # --- Lógica de Nomes de Moedas ---
    def add_coin_name(self, popup_instance):
        coin_name = popup_instance.ids.coin_name_input.text.strip()
        if coin_name and not any(c['name'] == coin_name for c in self.coin_types):
            self.coin_types.append({'name': coin_name, 'show_in_hud': False})
            self.player_inventory[coin_name] = 0 # Adiciona ao inventário
            popup_instance.dismiss()
            for w in self.root.walk():
                if isinstance(w, CoinNamePopup): self.update_coin_name_list(w.ids.coin_name_list)
    
    def delete_coin_name(self, coin_name, *args):
        self.coin_types = [c for c in self.coin_types if c['name'] != coin_name]
        if coin_name in self.player_inventory: del self.player_inventory[coin_name]
        self.update_inventory_display()
        for w in self.root.walk():
            if isinstance(w, CoinNamePopup): self.update_coin_name_list(w.ids.coin_name_list)

    def toggle_show_in_hud(self, coin_name, checkbox, value):
        for coin in self.coin_types:
            if coin['name'] == coin_name: coin['show_in_hud'] = value; break
        self.update_inventory_display()

    # ... (Restante das funções: update_coin_name_list, navegação, regras, etc. - sem alterações)
    def open_settings_popup(self): SettingsPopup().open()
    def open_coin_settings(self): 
        for w in self.root.walk():
            if isinstance(w, (SettingsPopup, CoinNamePopup, CoinRulePopup)): w.dismiss()
        CoinSettingsPopup().open()
    def open_coin_name_settings(self):
        for w in self.root.walk():
            if isinstance(w, CoinSettingsPopup): w.dismiss()
        CoinNamePopup().open()
    def open_add_coin_name_popup(self): AddCoinNamePopup().open()
    def open_coin_rule_settings(self):
        for w in self.root.walk():
            if isinstance(w, CoinSettingsPopup): w.dismiss()
        CoinRulePopup().open()
    def update_coin_name_list(self, grid_layout):
        grid_layout.clear_widgets()
        grid_layout.add_widget(Label(text='Nome', bold=True))
        grid_layout.add_widget(Label(text='Exibir no HUD', bold=True))
        grid_layout.add_widget(Label(text='Ação', bold=True))
        for coin in self.coin_types:
            grid_layout.add_widget(Label(text=coin['name']))
            chk = CheckBox(active=coin['show_in_hud'])
            chk.bind(active=partial(self.toggle_show_in_hud, coin['name']))
            grid_layout.add_widget(chk)
            del_btn = Button(text='Deletar', size_hint_x=None, width=150)
            del_btn.bind(on_press=partial(self.delete_coin_name, coin['name']))
            grid_layout.add_widget(del_btn)
    def add_coin_rule(self, *args):
        new_rule = {'id': self._next_rule_id, 'from_amount': 1, 'from_coin': '', 'to_amount': 1, 'to_coin': ''}
        self.coin_rules.append(new_rule)
        self._next_rule_id += 1
        for w in self.root.walk():
            if isinstance(w, CoinRulePopup): self.update_coin_rule_list(w.ids.coin_rule_list)
    def delete_coin_rule(self, rule_id, *args):
        self.coin_rules = [r for r in self.coin_rules if r['id'] != rule_id]
        for w in self.root.walk():
            if isinstance(w, CoinRulePopup): self.update_coin_rule_list(w.ids.coin_rule_list)
    def update_rule_part(self, rule_id, part, value, *args):
        for rule in self.coin_rules:
            if rule['id'] == rule_id:
                if part in ['from_amount', 'to_amount']:
                    try: value = int(value)
                    except ValueError: value = 1
                rule[part] = value
                break
    def update_coin_rule_list(self, grid_layout):
        grid_layout.clear_widgets()
        coin_names = [c['name'] for c in self.coin_types]
        for rule in self.coin_rules:
            from_amount_input = TextInput(text=str(rule['from_amount']))
            from_amount_input.bind(text=partial(self.update_rule_part, rule['id'], 'from_amount'))
            grid_layout.add_widget(from_amount_input)
            from_coin_spinner = Spinner(text=rule['from_coin'] or 'Selecionar', values=coin_names)
            from_coin_spinner.bind(text=partial(self.update_rule_part, rule['id'], 'from_coin'))
            grid_layout.add_widget(from_coin_spinner)
            grid_layout.add_widget(Label(text='='))
            to_amount_input = TextInput(text=str(rule['to_amount']))
            to_amount_input.bind(text=partial(self.update_rule_part, rule['id'], 'to_amount'))
            grid_layout.add_widget(to_amount_input)
            to_coin_spinner = Spinner(text=rule['to_coin'] or 'Selecionar', values=coin_names)
            to_coin_spinner.bind(text=partial(self.update_rule_part, rule['id'], 'to_coin'))
            grid_layout.add_widget(to_coin_spinner)
            del_btn = Button(text='X', size_hint_x=None, width=50)
            del_btn.bind(on_press=partial(self.delete_coin_rule, rule['id']))
            grid_layout.add_widget(del_btn)
