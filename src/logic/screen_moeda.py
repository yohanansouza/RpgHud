from kivy.uix.screenmanager import Screen
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivy.uix.button import Button
from kivy.metrics import dp
from src.utils.color_picker_utils import ColorPickerHandler, hex_to_rgba
import json
import os

class MoedaScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.moedas = []
        self.color_handler = ColorPickerHandler()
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
            # make Grupo header match the narrow column
            if header == 'Grupo':
                label.size_hint_x = None
                label.width = dp(80)
            table.add_widget(label)
        # Add rows
        for moeda in self.moedas:
            # Grupo
            text_field_grupo = MDTextField(text=moeda['grupo'], multiline=False)
            # make the Grupo column narrower
            text_field_grupo.size_hint_x = None
            text_field_grupo.width = dp(80)
            text_field_grupo.bind(text=lambda instance, value, m=moeda: self.update_moeda(m, 'grupo', value))
            table.add_widget(text_field_grupo)
            # Cor
            rgba = hex_to_rgba(moeda.get('cor', '#FFFFFF'))
            # create a small square button with the background color and no text
            color_button = Button(text='',
                                   background_normal='',
                                   background_color=rgba,
                                   size_hint=(None, None),
                                   size=(dp(36), dp(36)))
            color_button.bind(on_release=lambda instance, m=moeda: self.open_color_picker(m))
            table.add_widget(color_button)
            # Nome
            text_field_nome = MDTextField(text=moeda['nome'], multiline=False)
            text_field_nome.bind(text=lambda instance, value, m=moeda: self.update_moeda(m, 'nome', value))
            table.add_widget(text_field_nome)
            # Valor Acima
            text_field_acima = MDTextField(text=moeda['valor_acima'], multiline=False)
            text_field_acima.bind(text=lambda instance, value, m=moeda: self.update_moeda(m, 'valor_acima', value))
            table.add_widget(text_field_acima)
            # Valor Abaixo
            text_field_abaixo = MDTextField(text=moeda['valor_abaixo'], multiline=False)
            text_field_abaixo.bind(text=lambda instance, value, m=moeda: self.update_moeda(m, 'valor_abaixo', value))
            table.add_widget(text_field_abaixo)

    def open_color_picker(self, moeda):
        # pass the current hex color string and callback handlers
        self.color_handler.open_picker(
            moeda.get('cor', '#FFFFFF'),
            lambda color: self.on_color_selected(color, moeda),
            lambda color: self.on_cancel(color, moeda)
        )

    def on_color_selected(self, color, moeda):
        # color is hex string from handler
        self.update_moeda(moeda, 'cor', color)
        self.update_table()

    def on_cancel(self, color, moeda):
        # revert to initial color
        self.update_moeda(moeda, 'cor', color)
        self.update_table()

    def update_moeda(self, moeda, key, value):
        moeda[key] = value
        self.save_moedas()
