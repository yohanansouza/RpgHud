from kivy.uix.screenmanager import Screen
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
import json
import os

class MoedaScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.moedas = []
        self.load_moedas()

    def load_moedas(self):
        if os.path.exists('moedas.json'):
            with open('moedas.json', 'r') as f:
                self.moedas = json.load(f)
        self.update_table()

    def save_moedas(self):
        with open('moedas.json', 'w') as f:
            json.dump(self.moedas, f, indent=4)

    def add_moeda(self):
        self.moedas.append({
            'grupo': '',
            'cor': '#FFFFFF',
            'nome': '',
            'valor_acima': '',
            'valor_abaixo': ''
        })
        self.update_table()
        self.save_moedas()

    def remove_moeda(self):
        if self.moedas:
            self.moedas.pop()
            self.update_table()
            self.save_moedas()

    def update_table(self):
        table = self.ids.moeda_table
        # Clear existing rows except headers
        table.clear_widgets()
        # Re-add headers
        headers = ['Grupo', 'Cor', 'Nome', 'Valor Acima', 'Valor Abaixo']
        for header in headers:
            label = MDLabel(text=header, bold=True, halign='center')
            table.add_widget(label)
        # Add rows
        for moeda in self.moedas:
            for key in ['grupo', 'cor', 'nome', 'valor_acima', 'valor_abaixo']:
                text_field = MDTextField(text=moeda[key], multiline=False)
                text_field.bind(text=lambda instance, value, k=key, m=moeda: self.update_moeda(m, k, value))
                table.add_widget(text_field)

    def update_moeda(self, moeda, key, value):
        moeda[key] = value
        self.save_moedas()
