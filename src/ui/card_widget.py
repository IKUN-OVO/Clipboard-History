"""卡片组件 - 单条剪贴板记录的视觉展示"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
)


class CardWidget(QFrame):
    copy_requested = Signal(int)
    pin_requested = Signal(int)
    delete_requested = Signal(int)

    def __init__(self, entry: dict, parent=None):
        super().__init__(parent)
        self._entry_id = entry["id"]
        self._content_type = entry["content_type"]
        self._is_pinned = bool(entry["is_pinned"])
        self._setup_ui(entry)

    def _setup_ui(self, entry: dict):
        self.setObjectName("pinnedCard" if self._is_pinned else "clipboardCard")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(12, 10, 12, 8)
        main_layout.setSpacing(8)

        # 置顶标记
        if self._is_pinned:
            pin_label = QLabel("置顶")
            pin_label.setObjectName("pinIndicator")
            main_layout.addWidget(pin_label)

        # 预览区
        preview = QLabel(entry["preview_text"])
        preview.setWordWrap(True)
        preview.setMaximumHeight(60)
        preview.setTextFormat(Qt.PlainText)

        if self._content_type == "image" and entry.get("thumbnail"):
            pixmap = QPixmap()
            pixmap.loadFromData(entry["thumbnail"], "PNG")
            if not pixmap.isNull():
                scaled = pixmap.scaledToHeight(80, Qt.SmoothTransformation)
                preview.setPixmap(scaled)
                preview.setAlignment(Qt.AlignCenter)
                preview.setMaximumHeight(80)
                preview.setText("")
                main_layout.addWidget(preview)
        else:
            main_layout.addWidget(preview)

        # 底部操作栏
        bottom = QHBoxLayout()
        bottom.setSpacing(10)

        time_label = QLabel(entry["created_at"])
        time_label.setObjectName("timeLabel")

        copy_btn = QPushButton("复制")
        copy_btn.clicked.connect(lambda: self.copy_requested.emit(self._entry_id))

        pin_btn = QPushButton("取消置顶" if self._is_pinned else "置顶")
        pin_btn.clicked.connect(lambda: self.pin_requested.emit(self._entry_id))

        del_btn = QPushButton("删除")
        del_btn.setObjectName("deleteBtn")
        del_btn.clicked.connect(lambda: self.delete_requested.emit(self._entry_id))

        bottom.addWidget(time_label)
        bottom.addStretch()
        bottom.addWidget(copy_btn)
        bottom.addWidget(pin_btn)
        bottom.addWidget(del_btn)

        main_layout.addLayout(bottom)

    @property
    def entry_id(self):
        return self._entry_id
