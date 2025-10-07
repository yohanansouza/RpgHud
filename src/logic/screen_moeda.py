from kivy.uix.screenmanager import Screen
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRectangleFlatButton
from kivymd.uix.pickers import MDColorPicker
import json
import os

class MoedaScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.moedas = []
        self.current_moeda = None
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
            # Grupo
            text_field_grupo = MDTextField(text=moeda['grupo'], multiline=False)
            text_field_grupo.bind(text=lambda instance, value, m=moeda: self.update_moeda(m, 'grupo', value))
            table.add_widget(text_field_grupo)
            # Cor
            color_button = MDRectangleFlatButton(text='Selecionar Cor', md_bg_color=moeda['cor'])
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
        self.current_moeda = moeda
        color_picker = MDColorPicker(size_hint=(0.8, 0.8))
        color_picker.open()
        color_picker.bind(on_select_color=self.on_color_selected)

    def on_color_selected(self, instance, color):
        hex_color = '#{:02x}{:02x}{:02x}'.format(int(color[0]*255), int(color[1]*255), int(color[2]*255))
        self.update_moeda(self.current_moeda, 'cor', hex_color)
        self.update_table()  # To update the button color

    def update_moeda(self, moeda, key, value):
        moeda[key] = value
        self.save_moedas()
