from kivymd.app import MDApp
from kivy.uix.screenmanager import ScreenManager
from kivy.lang import Builder
from kivy.core.window import Window
from kivy.utils import platform

# Carrega o arquivo .kv da tela principal
Builder.load_file('src/layout/screen_main.kv')

from src.logic.screen_main import MainScreen
from src.logic.screen_settings import SettingsScreen
from src.logic.screen_moeda import MoedaScreen
from src.logic.screen_inventario import InventarioScreen
from src.logic.screen_ficha import FichaScreen
from src.logic.screen_diario import DiarioScreen

class HudApp(MDApp):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(MainScreen(name='main'))
        sm.add_widget(SettingsScreen(name='settings'))
        sm.add_widget(MoedaScreen(name='moeda'))
        sm.add_widget(InventarioScreen(name='inventario'))
        sm.add_widget(FichaScreen(name='ficha'))
        sm.add_widget(DiarioScreen(name='diario'))
        return sm

if __name__ == '__main__':
    if platform not in ('android', 'ios'):
        Window.size = (540, 1200)
        Window.borderless = False
        Window.resizable = True

    HudApp().run()
