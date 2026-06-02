"""系统托盘 - QSystemTrayIcon + 原生消息过滤器实现可靠的左键/右键响应"""

import ctypes
from ctypes import wintypes
import os
from PySide6.QtCore import QAbstractNativeEventFilter
from PySide6.QtGui import QIcon, QAction
from PySide6.QtWidgets import QSystemTrayIcon, QMenu, QApplication

WM_LBUTTONUP = 0x0202
WM_LBUTTONDBLCLK = 0x0203
WM_RBUTTONUP = 0x0205


class _TrayClickFilter(QAbstractNativeEventFilter):
    """拦截托盘回调消息，Qt 的 activated 信号在 Win11 上不触发左键，用此过滤器兜底"""

    def __init__(self, msg_ids: list[int], on_left_click, on_right_click):
        super().__init__()
        self._msg_ids = frozenset(msg_ids)
        self._left = on_left_click
        self._right = on_right_click

    def nativeEventFilter(self, event_type, message):
        try:
            msg = wintypes.MSG.from_address(int(message))
        except Exception:
            return False, 0
        if msg.message in self._msg_ids:
            if msg.lParam in (WM_LBUTTONUP, WM_LBUTTONDBLCLK):
                self._left()
                return True, 0
            elif msg.lParam == WM_RBUTTONUP:
                # 让 Qt 处理右键——它弹出 setContextMenu 设置的菜单
                return False, 0
        return False, 0


class TrayManager:
    def __init__(self, app: QApplication):
        self._app = app
        self._main_window = None

        icon_path = _find_icon()
        icon = QIcon(icon_path) if icon_path else QIcon()

        self._tray = QSystemTrayIcon(icon, app)
        self._tray.setToolTip("剪贴板历史")

        # 右键菜单
        menu = QMenu()
        show_action = QAction("显示窗口", menu)
        show_action.triggered.connect(self._on_show_window)
        menu.addAction(show_action)
        menu.addSeparator()
        quit_action = QAction("退出", menu)
        quit_action.triggered.connect(self._on_quit)
        menu.addAction(quit_action)
        self._tray.setContextMenu(menu)

        # 获取 Qt 内部托盘消息 ID
        user32 = ctypes.windll.user32
        msg_ids = [
            user32.RegisterWindowMessageW("QT_TRAY_ICON_MESSAGE"),
            user32.RegisterWindowMessageW("QSystemTrayIconMessageWindow"),
        ]

        # 原生消息过滤器拦截左键（Win11 上 Qt 可能不发送 Trigger）
        self._filter = _TrayClickFilter(msg_ids, self._on_left_click, self._on_right_click)
        app.installNativeEventFilter(self._filter)

        # 兜底：Qt 的 activated 信号（某些系统/版本可能仍然触发）
        self._tray.activated.connect(self._on_activated)

        self._tray.show()

    def set_main_window(self, window):
        self._main_window = window

    def _on_activated(self, reason):
        """兜底：某些系统上原生过滤器可能截获不到消息，此信号作为后备"""
        if reason != QSystemTrayIcon.ActivationReason.Context:
            self._on_left_click()

    def _on_left_click(self):
        if self._main_window:
            self._main_window.show_window()

    def _on_right_click(self):
        """右键由 QSystemTrayIcon.setContextMenu 自动处理，此方法保留备用"""
        pass

    def _on_show_window(self):
        if self._main_window:
            self._main_window.show_window()

    def _on_quit(self):
        from src.app import shutdown_app
        shutdown_app()

    def show(self):
        self._tray.show()

    def hide(self):
        self._tray.hide()


def _find_icon() -> str | None:
    candidates = [
        os.path.join(os.path.dirname(__file__), "..", "..", "resources", "icon.png"),
        os.path.join(os.path.dirname(__file__), "..", "resources", "icon.png"),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None
