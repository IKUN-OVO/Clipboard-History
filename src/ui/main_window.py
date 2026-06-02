"""主窗口 - 搜索栏 + 卡片列表 + 状态栏"""

import os
from PySide6.QtCore import Qt, QSize, QTimer, QMimeData
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QScrollArea, QPushButton, QLabel, QStatusBar,
    QApplication,
)
from PySide6.QtGui import QPixmap, QIcon, QImage
from src.data_manager import DataManager
from src.ui.card_widget import CardWidget
from src.ui.styles import APPLICATION_STYLESHEET
BATCH_SIZE = 50


def _find_icon() -> str | None:
    """查找图标文件，返回路径或 None"""
    candidates = [
        os.path.join(os.path.dirname(__file__), "..", "..", "resources", "icon.png"),
        os.path.join(os.path.dirname(__file__), "..", "resources", "icon.png"),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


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
        self.setMinimumSize(360, 280)
        self.resize(460, 400)
        self.setStyleSheet(APPLICATION_STYLESHEET)

        icon_path = _find_icon()
        if icon_path:
            self.setWindowIcon(QIcon(icon_path))

        self._setup_ui()
        self._load_entries()

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── 标题栏 ──
        header = QWidget()
        header.setObjectName("headerBar")
        header.setFixedHeight(44)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(12, 0, 12, 0)
        hl.setSpacing(8)

        icon_path = _find_icon()
        if icon_path:
            icon_lbl = QLabel()
            icon_lbl.setFixedSize(24, 24)
            icon_lbl.setScaledContents(True)
            icon_lbl.setPixmap(QPixmap(icon_path))
            hl.addWidget(icon_lbl)

        hl.addWidget(QLabel("剪贴板历史", objectName="headerTitle"))
        hl.addStretch()
        root.addWidget(header)

        # ── 操作栏 ──
        bar = QWidget(objectName="actionBar")
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(8, 6, 8, 8)
        bl.setSpacing(6)

        stop_btn = QPushButton("", objectName="stopBtn",
                               fixedSize=QSize(16, 16),
                               toolTip="停止程序", clicked=self._on_stop)

        self._search_input = QLineEdit(placeholderText="搜索...",
                                       clearButtonEnabled=True)
        self._search_input.textChanged.connect(self._on_search_text_changed)

        bl.addWidget(stop_btn)
        bl.addWidget(self._search_input)
        root.addWidget(bar)

        # ── 卡片滚动区 ──
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self._card_container = QWidget()
        self._card_layout = QVBoxLayout(self._card_container)
        self._card_layout.setContentsMargins(4, 4, 4, 4)
        self._card_layout.setSpacing(4)
        self._card_layout.setAlignment(Qt.AlignTop)

        self._scroll.setWidget(self._card_container)
        self._scroll.verticalScrollBar().valueChanged.connect(self._on_scroll)
        root.addWidget(self._scroll)

        # 空状态 / 加载更多（放在 card_layout 底部）
        self._empty_label = QLabel("还没有剪贴板记录，试着复制一些内容吧~",
                                   objectName="emptyHint", alignment=Qt.AlignCenter,
                                   visible=False)
        self._card_layout.addWidget(self._empty_label)

        self._load_more_btn = QPushButton("加载更多", objectName="loadMoreBtn",
                                          visible=False,
                                          clicked=self._load_entries)
        self._card_layout.addWidget(self._load_more_btn)

        # ── 状态栏 ──
        self._count_label = QLabel("共 0 条记录")
        sb = QStatusBar()
        sb.addWidget(self._count_label)
        sb.addPermanentWidget(QLabel("Ctrl+Shift+V 呼出窗口"))
        self.setStatusBar(sb)

    def _clear_cards(self):
        for card in self._cards:
            self._card_layout.removeWidget(card)
            card.hide()
            card.deleteLater()
        self._cards.clear()
        self._loaded_count = 0

    def _load_entries(self):
        entries = self._dm.get_entries(
            offset=self._loaded_count, limit=BATCH_SIZE, search=self._search_text)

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
            # 插在 load_more_btn 之前
            self._card_layout.insertWidget(self._card_layout.count() - 1, card)
            self._cards.append(card)

        self._loaded_count += len(entries)

        has_more = len(entries) == BATCH_SIZE
        self._load_more_btn.setVisible(has_more)
        if has_more:
            self._load_more_btn.setText(
                f"加载更多 (已显示 {self._loaded_count}/{self._dm.get_total_count(self._search_text)})")

        self._update_status()

    def _update_status(self):
        self._total_count = self._dm.get_total_count()
        self._count_label.setText(f"共 {self._total_count} 条记录")

    def _on_scroll(self, value):
        sb = self._scroll.verticalScrollBar()
        if sb and value >= sb.maximum() * 0.85 and self._load_more_btn.isVisible():
            self._load_entries()

    def _on_search_text_changed(self, text):
        self._search_text = text
        self._search_timer.stop()
        self._search_timer.start(300)

    def _do_search(self):
        self._clear_cards()
        self._load_entries()

    def add_new_entry(self, entry_data: dict):
        """新内容插入到所有置顶卡片之后"""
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

        # 找到第一个非置顶卡片的位置，插在它前面
        insert_idx = 0
        for c in self._cards:
            if c.is_pinned:
                insert_idx += 1
            else:
                break

        self._card_layout.insertWidget(insert_idx + 1, card)
        self._cards.insert(insert_idx, card)
        self._loaded_count += 1
        self._empty_label.setVisible(False)
        self._update_status()

    def _on_copy(self, entry_id: int):
        entry = self._dm.get_entry_by_id(entry_id)
        if entry is None:
            return

        if entry["content_type"] == "text":
            self._mark_self_write()
            QApplication.clipboard().setText(entry["content_text"])
        else:
            img_data = self._dm.get_full_image(entry_id)
            if not img_data:
                return
            qimage = QImage()
            qimage.loadFromData(img_data, "PNG")
            if qimage.isNull():
                return
            self._mark_self_write()
            mime = QMimeData()
            mime.setImageData(qimage)
            mime.setData("image/png", img_data)
            QApplication.clipboard().setMimeData(mime)

    @staticmethod
    def _mark_self_write():
        from src.app import get_clipboard_monitor
        monitor = get_clipboard_monitor()
        if monitor:
            monitor.mark_self_write()

    def _on_toggle_pin(self, entry_id: int):
        new_state = self._dm.toggle_pin(entry_id)
        for i, card in enumerate(self._cards):
            if card.entry_id == entry_id:
                card.update_pin_state(new_state)
                # 从当前位置移走
                self._card_layout.removeWidget(card)
                self._cards.pop(i)
                if new_state:
                    # 插入到所有置顶卡片之后（即置顶区末尾 = 索引0之后）
                    self._card_layout.insertWidget(1, card)
                    self._cards.insert(0, card)
                else:
                    # 移到所有置顶卡片之后
                    insert_idx = sum(1 for c in self._cards if c.is_pinned)
                    self._card_layout.insertWidget(insert_idx + 1, card)
                    self._cards.insert(insert_idx, card)
                card.show()
                break

    def _on_delete(self, entry_id: int):
        self._dm.delete_entry(entry_id)
        for i, card in enumerate(self._cards):
            if card.entry_id == entry_id:
                self._card_layout.removeWidget(card)
                card.hide()
                card.deleteLater()
                self._cards.pop(i)
                self._loaded_count -= 1
                break
        self._update_status()
        if not self._cards:
            self._empty_label.setVisible(True)
            self._load_more_btn.setVisible(False)

    def toggle_visibility(self):
        """双击托盘：始终显示窗口"""
        if self.isVisible() and not self.isMinimized():
            self.hide()
        else:
            self._show_and_focus()

    def show_window(self):
        """始终显示窗口（单击托盘 / 快捷键）"""
        if not self.isVisible() or self.isMinimized():
            self._show_and_focus()
        else:
            self.activateWindow()
            self.raise_()

    def _show_and_focus(self):
        self.setWindowState(self.windowState() & ~Qt.WindowMinimized)
        self.show()
        self.activateWindow()
        self.raise_()

    def closeEvent(self, event):
        if self._is_shutting_down:
            event.accept()
        else:
            event.ignore()
            self.hide()

    def _on_stop(self):
        self._is_shutting_down = True
        from src.app import shutdown_app
        shutdown_app()
