"""系统托盘 - 仅显示图标 + 双击切换窗口"""

import os
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QSystemTrayIcon, QApplication


class TrayManager:
    def __init__(self, app: QApplication):
        self._tray = QSystemTrayIcon(app)
        self._tray.setIcon(self._load_icon())
        self._tray.setToolTip("剪贴板历史")
        self._tray.activated.connect(self._on_activated)
        self._main_window = None

    @staticmethod
    def _load_icon() -> QIcon:
        # 优先使用打包后的图标文件
        paths = [
            os.path.join(os.path.dirname(__file__), "..", "..", "resources", "icon.png"),
            os.path.join(os.path.dirname(__file__), "..", "resources", "icon.png"),
        ]
        for p in paths:
            if os.path.exists(p):
                return QIcon(p)
        # fallback: 绘制简易图标
        return TrayManager._make_fallback_icon()

    @staticmethod
    def _make_fallback_icon() -> QIcon:
        from PySide6.QtGui import QPixmap, QPainter, QColor, QBrush, QPen
        pixmap = QPixmap(32, 32)
        pixmap.fill(QColor(0, 0, 0, 0))
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QBrush(QColor("#5b9bd5")))
        painter.setPen(QPen(QColor("#4a8ac4"), 1))
        painter.drawRoundedRect(4, 4, 24, 24, 6, 6)
        painter.setPen(QPen(QColor("#ffffff"), 2))
        painter.drawText(pixmap.rect(), 0x0084, "C")
        painter.end()
        return QIcon(pixmap)

    def set_main_window(self, window):
        self._main_window = window

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._main_window.toggle_visibility()

    def show(self):
        self._tray.show()

    def hide(self):
        self._tray.hide()
