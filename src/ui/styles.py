"""QSS 全局样式表 - 淡蓝色极简风格"""

APPLICATION_STYLESHEET = """
/* 全局 */
QMainWindow, QDialog {
    background-color: #eef3f8;
    font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
    font-size: 13px;
    color: #2c3e50;
}

/* ── 标题栏 ── */
QWidget#headerBar {
    background-color: #ffffff;
    border-bottom: 1px solid #e0e8f0;
}
QLabel#headerIcon {
    background-color: #5b9bd5;
    color: #ffffff;
    border-radius: 16px;
    font-size: 16px;
    font-weight: bold;
    min-width: 32px;
    min-height: 32px;
}
QLabel#headerTitle {
    color: #1a2a3a;
    font-size: 16px;
    font-weight: bold;
}

/* ── 操作栏 ── */
QWidget#actionBar {
    background-color: transparent;
}

/* 搜索栏 */
QLineEdit {
    background-color: #ffffff;
    border: 1px solid #dce4f0;
    border-radius: 20px;
    padding: 7px 18px;
    font-size: 13px;
    color: #2c3e50;
    min-height: 30px;
}
QLineEdit:focus {
    border-color: #5b9bd5;
    background-color: #fafcfd;
}
QLineEdit::placeholder {
    color: #b0bec5;
}

/* 滚动区 */
QScrollArea {
    border: none;
    background-color: transparent;
}
QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #c8d6e0;
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: #a0b8d0;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}

/* ── 卡片 ── */
QFrame#clipboardCard {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 12px;
    margin: 5px 10px;
}
QFrame#clipboardCard:hover {
    border-color: #a0c8e8;
    background-color: #fafcfd;
}
QFrame#pinnedCard {
    background-color: #eaf4fd;
    border: 1px solid #c5dff8;
    border-radius: 10px;
    padding: 12px;
    margin: 5px 10px;
}
QFrame#pinnedCard:hover {
    border-color: #5b9bd5;
}

/* 按钮 */
QPushButton {
    background-color: #ecf2f8;
    border: 1px solid #d4dde8;
    border-radius: 5px;
    padding: 5px 16px;
    color: #3a4a5a;
    font-size: 12px;
    min-height: 26px;
}
QPushButton:hover {
    background-color: #d8e5f2;
    border-color: #5b9bd5;
}
QPushButton:pressed {
    background-color: #5b9bd5;
    color: #ffffff;
}
QPushButton#deleteBtn {
    background-color: transparent;
    border: 1px solid transparent;
    color: #95a5a6;
    border-radius: 4px;
    padding: 3px 8px;
}
QPushButton#deleteBtn:hover {
    color: #e74c3c;
    background-color: #fdf0ef;
    border-color: #f5c6cb;
}
QPushButton#loadMoreBtn {
    background-color: transparent;
    border: 1px solid #dce6f0;
    color: #5b9bd5;
    font-size: 12px;
    padding: 7px 24px;
    border-radius: 16px;
}
QPushButton#loadMoreBtn:hover {
    background-color: #e3f0fc;
}
QPushButton#hideBtn {
    background-color: #5b9bd5;
    color: #ffffff;
    border: none;
    border-radius: 5px;
    font-size: 12px;
}
QPushButton#hideBtn:hover {
    background-color: #4a8ac4;
}
QPushButton#stopBtn {
    background-color: #e74c3c;
    border: none;
    border-radius: 8px;
    min-width: 16px;
    min-height: 16px;
}
QPushButton#stopBtn:hover {
    background-color: #c0392b;
}

/* 标签 */
QLabel#timeLabel {
    color: #95a5a6;
    font-size: 11px;
}
QLabel#pinIndicator {
    color: #5b9bd5;
    font-size: 12px;
    font-weight: bold;
}
QLabel#emptyHint {
    color: #b0bec5;
    font-size: 15px;
}

/* 状态栏 */
QStatusBar {
    background-color: #ffffff;
    border-top: 1px solid #e0e8f0;
    font-size: 12px;
    color: #95a5a6;
    padding: 4px 12px;
}

/* 设置对话框 */
QRadioButton {
    spacing: 8px;
    color: #2c3e50;
}
QGroupBox {
    font-weight: bold;
    color: #2c3e50;
    border: 1px solid #dce6f0;
    border-radius: 6px;
    margin-top: 8px;
    padding-top: 16px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}
"""
