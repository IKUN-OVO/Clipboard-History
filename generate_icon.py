"""生成应用图标 — 蓝底 + 实心白色剪贴板"""
import struct
from pathlib import Path
from PySide6.QtGui import QImage, QPainter, QColor, QBrush, QPen, QPainterPath
from PySide6.QtCore import Qt, QBuffer


def draw_clipboard_icon(size: int) -> QImage:
    """实心白色剪贴板，小尺寸也能看清"""
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(QColor(0, 0, 0, 0))

    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)

    # ── 蓝底圆角方片 ──
    m = size * 0.06
    bg_r = size * 0.20
    p.setBrush(QBrush(QColor("#5b9bd5")))
    p.setPen(Qt.NoPen)
    p.drawRoundedRect(m, m, size - 2 * m, size - 2 * m, bg_r, bg_r)

    # ── 实心白色剪贴板 ──
    bx = size * 0.22
    bw = size * 0.56
    by_top = size * 0.26
    by_bot = size * 0.80
    board_r = size * 0.07

    # 白色板体
    p.setBrush(QBrush(QColor("#ffffff")))
    p.setPen(Qt.NoPen)
    p.drawRoundedRect(bx, by_top, bw, by_bot - by_top, board_r, board_r)

    # ── 顶部夹子 (蓝灰色) ──
    clip_w = bw * 0.60
    clip_x = bx + (bw - clip_w) / 2
    clip_top = size * 0.14
    clip_h = size * 0.18
    clip_r = size * 0.05

    p.setBrush(QBrush(QColor("#4a8ac4")))
    p.drawRoundedRect(clip_x, clip_top, clip_w, clip_h, clip_r, clip_r)

    # ── 板上的横线 (蓝色，模拟文字) ──
    line_w = bw * 0.50
    line_x = bx + bw * 0.28
    line_spacing = size * 0.11
    base_y = by_top + size * 0.17

    line_pen = QPen(QColor("#b8d4f0"), size * 0.04, Qt.SolidLine, Qt.RoundCap)
    p.setPen(line_pen)
    for i in range(3):
        ly = base_y + i * line_spacing
        if ly + size * 0.05 < by_bot - size * 0.02:
            p.drawLine(line_x, ly, line_x + line_w, ly)

    p.end()
    return img


def save_ico(png_sizes: dict[int, bytes], path: str):
    with open(path, "wb") as f:
        num = len(png_sizes)
        f.write(struct.pack("<HHH", 0, 1, num))
        offset = 6 + 16 * num
        for size, data in png_sizes.items():
            s = size if size < 256 else 0
            f.write(struct.pack("<BBBBHHII", s, s, 0, 0, 1, 32, len(data), offset))
            offset += len(data)
        for _, data in png_sizes.items():
            f.write(data)


def main():
    resources = Path("d:/Deep seek Agent/agent/resources")
    resources.mkdir(exist_ok=True)

    img_256 = draw_clipboard_icon(256)
    img_256.save(str(resources / "icon.png"), "PNG")
    print(f"OK {resources / 'icon.png'}")

    png_sizes = {}
    for size in [16, 24, 32, 48, 64, 128, 256]:
        img = draw_clipboard_icon(size)
        buf = QBuffer()
        buf.open(QBuffer.ReadWrite)
        img.save(buf, "PNG")
        png_sizes[size] = buf.data().data()
        print(f"  {size}x{size}")

    save_ico(png_sizes, str(resources / "icon.ico"))
    print(f"OK {resources / 'icon.ico'}")


if __name__ == "__main__":
    main()
