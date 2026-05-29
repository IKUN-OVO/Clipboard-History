"""设置对话框"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox, QRadioButton,
    QPushButton, QLabel, QSpinBox, QFormLayout, QCheckBox,
)
from PySide6.QtCore import Qt

from src.config import AppConfig
from src.ui.styles import APPLICATION_STYLESHEET
from src.startup_manager import enable_auto_start, disable_auto_start


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._config = AppConfig.load()
        self.setWindowTitle("设置")
        self.setMinimumWidth(360)
        self.setStyleSheet(APPLICATION_STYLESHEET)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        # 保留天数
        group1 = QGroupBox("数据保留天数")
        g1_layout = QVBoxLayout(group1)
        self._radio_1 = QRadioButton("1 天")
        self._radio_3 = QRadioButton("3 天")
        self._radio_5 = QRadioButton("5 天")
        g1_layout.addWidget(self._radio_1)
        g1_layout.addWidget(self._radio_3)
        g1_layout.addWidget(self._radio_5)

        if self._config.retention_days == 1:
            self._radio_1.setChecked(True)
        elif self._config.retention_days == 5:
            self._radio_5.setChecked(True)
        else:
            self._radio_3.setChecked(True)

        layout.addWidget(group1)

        # 图片上限
        group2 = QGroupBox("图片存储")
        form = QFormLayout(group2)
        self._img_spin = QSpinBox()
        self._img_spin.setRange(1, 100)
        self._img_spin.setValue(self._config.max_image_mb)
        self._img_spin.setSuffix(" MB")
        form.addRow("超过后仅存缩略图:", self._img_spin)
        layout.addWidget(group2)

        # 开机自启
        group3 = QGroupBox("启动设置")
        g3_layout = QVBoxLayout(group3)
        self._auto_start_cb = QCheckBox("开机自动启动")
        self._auto_start_cb.setChecked(self._config.auto_start)
        g3_layout.addWidget(self._auto_start_cb)
        layout.addWidget(group3)

        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self._on_save)
        save_btn.setStyleSheet("QPushButton{background:#5b9bd5;color:white;border:none;}")
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        layout.addLayout(btn_layout)
        layout.addStretch()

    def _on_save(self):
        if self._radio_1.isChecked():
            days = 1
        elif self._radio_5.isChecked():
            days = 5
        else:
            days = 3

        self._config.retention_days = days
        self._config.max_image_mb = self._img_spin.value()
        self._config.auto_start = self._auto_start_cb.isChecked()
        self._config.save()

        if self._config.auto_start:
            enable_auto_start()
        else:
            disable_auto_start()

        self.accept()
