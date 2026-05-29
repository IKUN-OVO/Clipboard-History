"""全局热键 - Ctrl+Shift+V 呼出窗口"""

import ctypes
from PySide6.QtCore import QObject, Signal, QAbstractNativeEventFilter
from PySide6.QtWidgets import QMessageBox


MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_NOREPEAT = 0x4000
VK_V = 0x56
HOTKEY_ID = 1
WM_HOTKEY = 0x0312


class HotkeyEventFilter(QObject, QAbstractNativeEventFilter):
    activated = Signal()

    def nativeEventFilter(self, event_type, message):
        msg = ctypes.wintypes.MSG.from_address(int(message))
        if msg.message == WM_HOTKEY and msg.wParam == HOTKEY_ID:
            self.activated.emit()
            return True, 0
        return False, 0


class HotkeyManager(QObject):
    hotkey_activated = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._filter = HotkeyEventFilter()
        self._filter.activated.connect(self.hotkey_activated.emit)
        self._hwnd = 0
        self._registered = False

    def register(self, hwnd: int) -> bool:
        self._hwnd = hwnd
        result = ctypes.windll.user32.RegisterHotKey(
            hwnd, HOTKEY_ID, MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, VK_V
        )
        if result:
            self._registered = True
            return True
        return False

    def unregister(self):
        if self._registered and self._hwnd:
            ctypes.windll.user32.UnregisterHotKey(self._hwnd, HOTKEY_ID)
            self._registered = False

    def install_filter(self, app):
        app.installNativeEventFilter(self._filter)
