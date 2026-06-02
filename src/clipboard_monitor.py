"""剪贴板监控 - 序列号轮询，检测文本和图片变化"""

import ctypes
import time
import hashlib
from PySide6.QtCore import Qt, QObject, QTimer, Signal, QMimeData
from PySide6.QtGui import QImage, QPixmap, QClipboard
from PySide6.QtWidgets import QApplication

THUMBNAIL_MAX_WIDTH = 200


class ClipboardMonitor(QObject):
    content_captured = Signal(dict)

    def __init__(self, app: QApplication, max_image_mb: int = 10, parent=None):
        super().__init__(parent)
        self._app = app
        self._clipboard = app.clipboard()
        self._max_image_bytes = max_image_mb * 1024 * 1024
        self._last_seq = self._get_sequence()
        self._last_text_hash = ""
        self._last_image_hash = ""
        self._last_capture_time = 0.0
        self._self_write_pending = False
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._poll)
        self._timer.setInterval(500)

    def start(self):
        self._last_seq = self._get_sequence()
        self._timer.start()

    def stop(self):
        self._timer.stop()

    def mark_self_write(self):
        """标记程序自身回写，防止循环记录"""
        self._self_write_pending = True

    def _get_sequence(self) -> int:
        try:
            return ctypes.windll.user32.GetClipboardSequenceNumber()
        except Exception:
            return 0

    def _poll(self):
        seq = self._get_sequence()
        if seq == 0 or seq == self._last_seq:
            return
        self._last_seq = seq

        if self._self_write_pending:
            self._self_write_pending = False
            return

        self._capture()

    def _capture(self):
        mime = self._clipboard.mimeData()
        if mime is None:
            return

        if mime.hasImage():
            self._capture_image(mime)
        elif mime.hasText():
            text = mime.text()
            if text and text.strip():
                self._capture_text(text.strip())

    def _capture_text(self, text: str):
        h = hashlib.md5(text.encode("utf-8")).hexdigest()
        now = time.time()
        if h == self._last_text_hash and (now - self._last_capture_time) < 5:
            return
        self._last_text_hash = h
        self._last_capture_time = now

        preview = text.replace("\n", " ").replace("\r", " ")[:200]
        self.content_captured.emit({
            "type": "text",
            "content_text": text,
            "preview_text": preview,
        })

    def _capture_image(self, mime: QMimeData):
        image = mime.imageData()
        if image is None:
            return

        if isinstance(image, QImage):
            qimage = image
        elif isinstance(image, QPixmap):
            qimage = image.toImage()
        else:
            return

        raw_png = self._to_png_bytes(qimage)
        if raw_png is None:
            return

        h = hashlib.md5(raw_png).hexdigest()
        now = time.time()
        if h == self._last_image_hash and (now - self._last_capture_time) < 5:
            return
        self._last_image_hash = h
        self._last_capture_time = now

        w, h_img = qimage.width(), qimage.height()
        size_desc = f"{w}x{h_img}"

        # 缩略图（保持宽高比）
        thumb = qimage.scaled(
            THUMBNAIL_MAX_WIDTH, 120,
            aspectMode=Qt.AspectRatioMode.KeepAspectRatio,
            mode=Qt.TransformationMode.SmoothTransformation,
        )
        thumb_bytes = self._to_png_bytes(thumb)

        # 大图判断
        if len(raw_png) > self._max_image_bytes:
            image_data = None
        else:
            image_data = raw_png

        self.content_captured.emit({
            "type": "image",
            "content_image": image_data if image_data else thumb_bytes,
            "preview_text": f"[图片 {size_desc}]",
            "thumbnail": thumb_bytes,
            "image_size": size_desc,
        })

    @staticmethod
    def _to_png_bytes(qimage: QImage) -> bytes | None:
        import io
        buf = io.BytesIO()
        ok = qimage.save(buf, "PNG")
        if not ok:
            return None
        return buf.getvalue()
