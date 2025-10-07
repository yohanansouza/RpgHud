from kivymd.uix.pickers import MDColorPicker
from kivy.clock import Clock


class ColorPickerHandler:
    def __init__(self):
        self.callback = None
        self.cancel_callback = None
        self.initial_color = None
        self.color_selected = False
        self.color_picker = None
        self._bound_confirm_widget = None
        self._bound_cancel_widget = None
        self._last_color = None
        self._last_button_pressed = None

    def open_picker(self, initial_color, select_callback, cancel_callback=None):
        self.initial_color = initial_color
        self.callback = select_callback
        self.cancel_callback = cancel_callback
        self.color_selected = False
        self._last_color = None
        self._last_button_pressed = None
        color_picker = MDColorPicker(size_hint=(0.8, 0.8))
        self.color_picker = color_picker
        color_picker.open()
        # schedule binding to allow picker to build its children
        Clock.schedule_once(lambda dt: self._bind_action_buttons(), 0.2)
        # Bind to the public on_release event which is fired when the SELECT button is pressed
        try:
            color_picker.bind(on_release=self._on_release_confirm)
        except Exception:
            # fallback to binding on_select_color to capture a selection
            try:
                color_picker.bind(on_select_color=self._on_select_color_fallback)
            except Exception:
                pass
        # Always store last color movements
        try:
            color_picker.bind(on_select_color=self._on_select_color_fallback)
        except Exception:
            pass
        color_picker.bind(on_dismiss=self.on_dismiss)

    def _bind_action_buttons(self):
        # Keep binding to inner Confirm/Cancel buttons as additional safety
        color_picker = self.color_picker
        if not color_picker:
            return
        confirm_texts = {'select', 'selectar', 'ok', 'apply', 'confirm', 'save', 'salvar', 'selecionar'}
        cancel_texts = {'cancel', 'cancelar'}
        for widget in color_picker.walk():
            try:
                if hasattr(widget, 'text') and isinstance(widget.text, str):
                    txt = widget.text.strip().lower()
                    if txt in confirm_texts and not self._bound_confirm_widget:
                        widget.bind(on_release=self._on_confirm_widget_release)
                        self._bound_confirm_widget = widget
                    elif txt in cancel_texts and not self._bound_cancel_widget:
                        widget.bind(on_release=self._on_cancel_widget_release)
                        self._bound_cancel_widget = widget
                    if self._bound_confirm_widget and self._bound_cancel_widget:
                        return
            except Exception:
                continue

    def _normalize_color(self, color):
        # color may be (r,g,b) floats 0-1 or ints 0-255, or list
        if not color:
            return None
        try:
            vals = list(color)
            if len(vals) >= 3:
                r, g, b = vals[0], vals[1], vals[2]
                # detect int 0-255
                if r > 1 or g > 1 or b > 1:
                    r = r / 255.0
                    g = g / 255.0
                    b = b / 255.0
                return (r, g, b)
        except Exception:
            return None
        return None

    def _rgba_to_hex(self, rgba):
        try:
            norm = self._normalize_color(rgba)
            if not norm:
                return None
            r, g, b = norm
            return '#{:02x}{:02x}{:02x}'.format(int(r*255), int(g*255), int(b*255))
        except Exception:
            return None

    def _on_release_confirm(self, instance, type_color=None, selected_color=None):
        """Called when MDColorPicker dispatches on_release (SELECT pressed).
        Args: (instance_color_picker, type_color, selected_color)
        """
        self._last_button_pressed = 'confirm'
        self.color_selected = True
        hex_color = None
        # selected_color can be a list [r,g,b,a] (floats) or a HEX string
        if selected_color is not None:
            # if it's a string (hex)
            if isinstance(selected_color, str):
                hex_color = selected_color
            else:
                hex_color = self._rgba_to_hex(selected_color)
        # fallback to last tracked color
        if not hex_color and getattr(self, '_last_color', None):
            hex_color = self._rgba_to_hex(self._last_color)
        if not hex_color:
            hex_color = self.initial_color
        # debug
        print('[ColorPickerHandler] on_release_confirm hex:', hex_color)
        if self.callback:
            try:
                self.callback(hex_color)
            except Exception as e:
                print('[ColorPickerHandler] callback exception:', e)
        # dismiss picker (will trigger on_dismiss but color_selected is True so cancel won't fire)
        try:
            self.color_picker.dismiss()
        except Exception:
            pass

    def _on_confirm_widget_release(self, instance):
        # inner button pressed — treat like confirm
        self._last_button_pressed = 'confirm'
        self._on_release_confirm(instance)

    def _on_cancel_widget_release(self, instance):
        self._last_button_pressed = 'cancel'
        try:
            self.color_picker.dismiss()
        except Exception:
            pass

    def _on_select_color_fallback(self, instance, color):
        # store last color movements
        self._last_color = color

    def on_dismiss(self, instance):
        # If confirm button wasn't pressed but last_button_pressed is set accordingly
        print('[ColorPickerHandler] on_dismiss last_button:', self._last_button_pressed, 'last_color:', self._last_color)
        if self._last_button_pressed == 'cancel':
            if self.cancel_callback:
                try:
                    self.cancel_callback(self.initial_color)
                except Exception:
                    pass
        elif self._last_button_pressed == 'confirm':
            # already handled by _on_release_confirm
            pass
        else:
            # No explicit button press detected. Use _last_color to decide
            if self.color_selected:
                pass
            else:
                if getattr(self, '_last_color', None):
                    last_hex = self._rgba_to_hex(self._last_color)
                    init_hex = self.initial_color
                    if last_hex and init_hex and last_hex.lower().lstrip('#') != init_hex.lower().lstrip('#'):
                        if self.callback:
                            try:
                                self.callback(last_hex)
                            except Exception:
                                pass
                    else:
                        if self.cancel_callback:
                            try:
                                self.cancel_callback(self.initial_color)
                            except Exception:
                                pass
                else:
                    if self.cancel_callback:
                        try:
                            self.cancel_callback(self.initial_color)
                        except Exception:
                            pass
        # cleanup
        if self._bound_confirm_widget:
            try:
                self._bound_confirm_widget.unbind(on_release=self._on_confirm_widget_release)
            except Exception:
                pass
            self._bound_confirm_widget = None
        if self._bound_cancel_widget:
            try:
                self._bound_cancel_widget.unbind(on_release=self._on_cancel_widget_release)
            except Exception:
                pass
            self._bound_cancel_widget = None
        self.color_selected = False
        self._last_color = None
        self._last_button_pressed = None


# Utility

def hex_to_rgba(hex_color):
    """Converte '#RRGGBB' ou 'RRGGBB' para [r,g,b,a] floats 0-1."""
    if not hex_color:
        return [1, 1, 1, 1]
    s = hex_color.strip()
    if s.startswith('#'):
        s = s[1:]
    if len(s) == 6:
        try:
            r = int(s[0:2], 16) / 255.0
            g = int(s[2:4], 16) / 255.0
            b = int(s[4:6], 16) / 255.0
            return [r, g, b, 1]
        except Exception:
            return [1,1,1,1]
    return [1,1,1,1]
