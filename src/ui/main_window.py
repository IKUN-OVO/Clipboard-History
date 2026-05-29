"""主窗口 - 搜索栏 + 卡片列表 + 状态栏"""

import os
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QScrollArea, QPushButton, QLabel, QStatusBar,
    QApplication,
)
from PySide6.QtGui import QPixmap, QIcon
from src.data_manager import DataManager
from src.ui.card_widget import CardWidget
from src.ui.styles import APPLICATION_STYLESHEET


BATCH_SIZE = 50


class MainWindow(QMainWindow):
    def __init__(self, data_manager: DataManager, parent=None):
        super().__init__(parent)
        self._dm = data_manager
        self._loaded_count = 0
        self._total_count = 0
        self._cards: list[CardWidget] = []
        self._search_text = ""
        self._search_timer = QTimer(self)
        self._search_timer.setSingleShot(True)
        self._search_timer.timeout.connect(self._do_search)
        self._is_shutting_down = False

        self.setWindowTitle("剪贴板历史")
        self._set_window_icon()
        self.setMinimumSize(500, 400)
        self.resize(800, 550)
        self.setStyleSheet(APPLICATION_STYLESHEET)

        self._setup_ui()
        self._load_entries()

    def _set_window_icon(self):
        icon_paths = [
            os.path.join(os.path.dirname(__file__), "..", "..", "resources", "icon.png"),
            os.path.join(os.path.dirname(__file__), "..", "resources", "icon.png"),
        ]
        for p in icon_paths:
            if os.path.exists(p):
                self.setWindowIcon(QIcon(p))
                return

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── 标题栏 ──
        header = QWidget()
        header.setObjectName("headerBar")
        header.setFixedHeight(56)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(16, 0, 16, 0)
        header_layout.setSpacing(10)

        icon_lbl = QLabel()
        icon_lbl.setObjectName("headerIcon")
        icon_lbl.setFixedSize(32, 32)
        icon_lbl.setAlignment(Qt.AlignCenter)
        icon_lbl.setScaledContents(True)
        # 加载图标文件
        icon_paths = [
            os.path.join(os.path.dirname(__file__), "..", "..", "resources", "icon.png"),
            os.path.join(os.path.dirname(__file__), "..", "resources", "icon.png"),
        ]
        icon_found = False
        for p in icon_paths:
            if os.path.exists(p):
                icon_lbl.setPixmap(QPixmap(p))
                icon_found = True
                break
        if not icon_found:
            icon_lbl.setText("C")
            icon_lbl.setStyleSheet("background-color: #5b9bd5; color: #fff; "
                                   "border-radius: 16px; font-weight: bold; font-size: 16px;")

        title_lbl = QLabel("剪贴板历史")
        title_lbl.setObjectName("headerTitle")

        header_layout.addWidget(icon_lbl)
        header_layout.addWidget(title_lbl)
        header_layout.addStretch()

        layout.addWidget(header)

        # ── 操作栏：隐藏 + 停止 + 搜索 ──
        action_bar = QWidget()
        action_bar.setObjectName("actionBar")
        action_layout = QHBoxLayout(action_bar)
        action_layout.setContentsMargins(12, 8, 12, 10)
        action_layout.setSpacing(8)

        hide_btn = QPushButton("隐藏")
        hide_btn.setObjectName("hideBtn")
        hide_btn.setFixedSize(52, 30)
        hide_btn.clicked.connect(self.hide)

        stop_btn = QPushButton("停止")
        stop_btn.setObjectName("stopBtn")
        stop_btn.setFixedSize(52, 30)
        stop_btn.clicked.connect(self._on_stop)

        self._search_input = QLineEdit()
        self._search_input.setPlaceholderText("搜索剪贴板历史...")
        self._search_input.textChanged.connect(self._on_search_text_changed)

        action_layout.addWidget(hide_btn)
        action_layout.addWidget(stop_btn)
        action_layout.addWidget(self._search_input)
        layout.addWidget(action_bar)

        # 卡片滚动区
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self._card_container = QWidget()
        self._card_layout = QVBoxLayout(self._card_container)
        self._card_layout.setContentsMargins(4, 4, 4, 4)
        self._card_layout.setSpacing(4)
        self._card_layout.setAlignment(Qt.AlignTop)

        scroll.setWidget(self._card_container)
        scroll.verticalScrollBar().valueChanged.connect(self._on_scroll)
        layout.addWidget(scroll)

        # 加载更多按钮
        self._load_more_btn = QPushButton("加载更多")
        self._load_more_btn.setObjectName("loadMoreBtn")
        self._load_more_btn.clicked.connect(self._load_entries)
        self._load_more_btn.setVisible(False)
        self._card_layout.addWidget(self._load_more_btn)

        # 空状态提示
        self._empty_label = QLabel("还没有剪贴板记录，试着复制一些内容吧~")
        self._empty_label.setObjectName("emptyHint")
        self._empty_label.setAlignment(Qt.AlignCenter)
        self._empty_label.setVisible(False)
        self._card_layout.addWidget(self._empty_label)

        # 状态栏
        self._status_bar = QStatusBar()
        self._status_bar.setStyleSheet(self.styleSheet())
        self._count_label = QLabel("共 0 条记录")
        self._status_bar.addWidget(self._count_label)
        self._status_bar.addPermanentWidget(QLabel("Ctrl+Shift+V 呼出窗口"))
        self.setStatusBar(self._status_bar)

    def _clear_cards(self):
        for card in self._cards:
            card.setParent(None)
            card.deleteLater()
        self._cards.clear()
        self._loaded_count = 0

    def _load_entries(self):
        entries = self._dm.get_entries(
            offset=self._loaded_count,
            limit=BATCH_SIZE,
            search=self._search_text,
        )
        if not entries and self._loaded_count == 0:
            self._empty_label.setVisible(True)
            self._load_more_btn.setVisible(False)
            self._update_status()
            return

        self._empty_label.setVisible(False)

        for entry in entries:
            card = CardWidget(entry)
            card.copy_requested.connect(self._on_copy)
            card.pin_requested.connect(self._on_toggle_pin)
            card.delete_requested.connect(self._on_delete)
            # 插入到"加载更多"按钮之前
            self._card_layout.insertWidget(self._card_layout.count() - 1, card)
            self._cards.append(card)

        self._loaded_count += len(entries)
        self._total_count = self._dm.get_total_count()

        self._load_more_btn.setVisible(len(entries) == BATCH_SIZE)
        if self._load_more_btn.isVisible():
            self._load_more_btn.setText(
                f"加载更多 (已显示 {self._loaded_count}/{self._total_count})"
            )

        self._update_status()

    def _update_status(self):
        self._total_count = self._dm.get_total_count()
        self._count_label.setText(f"共 {self._total_count} 条记录")

    def _on_scroll(self, value):
        scrollbar = self.findChild(QScrollArea).verticalScrollBar()
        if scrollbar and value >= scrollbar.maximum() * 0.85:
            if self._load_more_btn.isVisible():
                self._load_entries()

    def _on_search_text_changed(self, text):
        self._search_text = text
        self._search_timer.stop()
        self._search_timer.start(300)

    def _do_search(self):
        self._clear_cards()
        self._load_entries()

    def add_new_entry(self, entry_data: dict):
        """收到 ClipboardMonitor 新内容信���后，在顶部插入新卡片"""
        self._total_count = self._dm.get_total_count()
        entry = {
            "id": entry_data.get("id", 0),
            "content_type": entry_data["type"],
            "preview_text": entry_data["preview_text"],
            "thumbnail": entry_data.get("thumbnail"),
            "image_size": entry_data.get("image_size", ""),
            "is_pinned": 0,
            "created_at": entry_data.get("created_at", ""),
        }
        card = CardWidget(entry)
        card.copy_requested.connect(self._on_copy)
        card.pin_requested.connect(self._on_toggle_pin)
        card.delete_requested.connect(self._on_delete)
        self._card_layout.insertWidget(0, card)
        self._cards.insert(0, card)
        self._loaded_count += 1
        self._empty_label.setVisible(False)
        self._update_status()

    def _on_copy(self, entry_id: int):
        entry = self._dm.get_entry_by_id(entry_id)
        if entry is None:
            return
        clipboard = QApplication.clipboard()

        from src.app import get_clipboard_monitor
        monitor = get_clipboard_monitor()
        if monitor:
            monitor.mark_self_write()

        if entry["content_type"] == "text":
            clipboard.setText(entry["content_text"])
        else:
            img_data = self._dm.get_full_image(entry_id)
            if img_data:
                pixmap = QPixmap()
                pixmap.loadFromData(img_data, "PNG")
                clipboard.setPixmap(pixmap)

    def _on_toggle_pin(self, entry_id: int):
        self._dm.toggle_pin(entry_id)
        self._refresh_all()

    def _on_delete(self, entry_id: int):
        self._dm.delete_entry(entry_id)
        self._refresh_all()

    def _refresh_all(self):
        self._clear_cards()
        self._load_entries()

    def closeEvent(self, event):
        """关闭窗口：停止时真正退出，否则最小化到任务栏"""
        if self._is_shutting_down:
            event.accept()
        else:
            event.ignore()
            self.showMinimized()

    def toggle_visibility(self):
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.activateWindow()
            self.raise_()

    def _on_stop(self):
        self._is_shutting_down = True
        from src.app import shutdown_app
        shutdown_app()

