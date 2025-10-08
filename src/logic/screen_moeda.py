from kivy.uix.screenmanager import Screen
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivy.uix.boxlayout import BoxLayout
from kivy.metrics import dp
from kivymd.uix.button import MDIconButton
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
        # Re-add headers as a horizontal BoxLayout row
        headers = ['Grupo', 'Cor', 'Nome', 'Valor Acima', 'Valor Abaixo']
        header_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(36), spacing=dp(5))
        for header in headers:
            label = MDLabel(text=header, bold=True, halign='center')
            if header == 'Grupo':
                label.size_hint_x = None
                label.width = dp(40)
            elif header == 'Cor':
                label.size_hint_x = None
                label.width = dp(48)
            else:
                label.size_hint_x = 1
            header_row.add_widget(label)
        table.add_widget(header_row)
        # Add rows
        for moeda in self.moedas:
            # Build a horizontal row for this moeda
            row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(60), spacing=dp(5))
            # Grupo (narrow)
            text_field_grupo = MDTextField(text=moeda['grupo'], multiline=False)
            text_field_grupo.size_hint_x = None
            text_field_grupo.width = dp(40)
            text_field_grupo.bind(text=lambda instance, value, m=moeda: self.update_moeda(m, 'grupo', value))
            row.add_widget(text_field_grupo)
            # Cor (icon button)
            rgba = hex_to_rgba(moeda.get('cor', '#FFFFFF'))
            # MDIconButton with custom icon color to represent the selected color
            color_button = MDIconButton(icon='stop',
                                        size_hint=(None, None),
                                        size=(dp(44), dp(44)),
                                        theme_text_color='Custom',
                                        text_color=tuple(rgba[:3]))
            color_button.bind(on_release=lambda instance, m=moeda: self.open_color_picker(m))
            row.add_widget(color_button)
            # Nome (stretch)
            text_field_nome = MDTextField(text=moeda['nome'], multiline=False)
            text_field_nome.size_hint_x = 1
            text_field_nome.bind(text=lambda instance, value, m=moeda: self.update_moeda(m, 'nome', value))
            row.add_widget(text_field_nome)
            # Valor Acima
            text_field_acima = MDTextField(text=moeda['valor_acima'], multiline=False)
            text_field_acima.size_hint_x = 1
            text_field_acima.bind(text=lambda instance, value, m=moeda: self.update_moeda(m, 'valor_acima', value))
            row.add_widget(text_field_acima)
            # Valor Abaixo
            text_field_abaixo = MDTextField(text=moeda['valor_abaixo'], multiline=False)
            text_field_abaixo.size_hint_x = 1
            text_field_abaixo.bind(text=lambda instance, value, m=moeda: self.update_moeda(m, 'valor_abaixo', value))
            row.add_widget(text_field_abaixo)

            table.add_widget(row)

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
