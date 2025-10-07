from kivymd.uix.pickers import MDColorPicker

class ColorPickerHandler:
    def __init__(self):
        self.callback = None
        self.cancel_callback = None
        self.initial_color = None
        self.color_selected = False
        self.color_picker = None

    def open_picker(self, initial_color, select_callback, cancel_callback=None):
        self.initial_color = initial_color
        self.callback = select_callback
        self.cancel_callback = cancel_callback
        self.color_selected = False
        color_picker = MDColorPicker(size_hint=(0.8, 0.8))
        self.color_picker = color_picker
        color_picker.open()
        # Find the OK button
        for widget in color_picker.walk():
            if hasattr(widget, 'text') and widget.text == 'Select':
                widget.bind(on_release=self.on_ok)
                break
        color_picker.bind(on_dismiss=self.on_dismiss)

    def on_ok(self, instance):
        self.color_selected = True
        rgba = self.color_picker.rgba
        hex_color = '#{:02x}{:02x}{:02x}'.format(int(rgba[0]*255), int(rgba[1]*255), int(rgba[2]*255))
        if self.callback:
            self.callback(hex_color)

    def on_dismiss(self, instance):
        if not self.color_selected:
            if self.cancel_callback:
                self.cancel_callback(self.initial_color)
        self.color_selected = False
