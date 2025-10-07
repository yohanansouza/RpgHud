from kivymd.app import MDApp
from kivy.uix.screenmanager import ScreenManager
from kivy.lang import Builder
from kivy.core.window import Window
from kivy.utils import platform

# Carrega o arquivo .kv da tela principal
Builder.load_file('screen_main.kv')

from screen_main import MainScreen, SettingsScreen, InventarioScreen, FichaScreen, DiarioScreen

class HudApp(MDApp):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(MainScreen(name='main'))
        sm.add_widget(SettingsScreen(name='settings'))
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
