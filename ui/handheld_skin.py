"""Paint the handheld in a 724 × 426 design coordinate system."""

import random
from pathlib import Path

from PyQt6.QtCore import QElapsedTimer, QPointF, QRect, QRectF, QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import (
    QColor, QFont, QFontMetricsF, QLinearGradient, QPainter, QPainterPath,
    QPen, QPixmap, QRadialGradient,
)
from PyQt6.QtWidgets import QWidget

from ui.blue_wave import draw_wallpaper
from ui.segment_display import filename_strip


DEVICE_SIZE = QSize(724, 426)
SHADOW_MARGIN = 16
LEFT = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
CENTER = Qt.AlignmentFlag.AlignCenter


def font(size, bold=False):
    face = QFont("Segoe UI")
    face.setPixelSize(size)
    if bold:
        face.setWeight(QFont.Weight.DemiBold)
    return face


def vertical(top, bottom, *stops):
    gradient = QLinearGradient(0, top, 0, bottom)
    for offset, color in stops:
        gradient.setColorAt(offset, QColor(color))
    return gradient


def rounded(rect, radius):
    path = QPainterPath()
    path.addRoundedRect(rect, radius, radius)
    return path


def widget_painter(widget):
    painter = QPainter(widget)
    painter.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
    painter.setWindow(0, 0, widget.design_size.width(), widget.design_size.height())
    return painter


def _grain_tile():
    """A repeating, low-contrast stipple for the graphite finish."""
    tile = QPixmap(96, 96)
    tile.fill(Qt.GlobalColor.transparent)
    painter = QPainter(tile)
    rng = random.Random(31)
    for y in range(tile.height()):
        for x in range(tile.width()):
            gray = rng.choice((0, 255))
            painter.setPen(QColor(gray, gray, gray, rng.randrange(6 if gray else 22)))
            painter.drawPoint(x, y)
    painter.end()
    return tile


class HandheldFrame(QWidget):
    """Keep the shell, buttons and hit targets aligned when maximized."""

    def __init__(self):
        super().__init__()
        self._controls = []
        self._grain = _grain_tile()

    def place(self, widget, x, y, width, height):
        widget.setParent(self)
        widget.design_size = QSize(width, height)
        self._controls.append((widget, QRect(x, y, width, height)))
        return widget

    def resizeEvent(self, event):
        margin = 0 if self.window().isMaximized() else SHADOW_MARGIN
        available = self.size() - QSize(2 * margin, 2 * margin)
        size = DEVICE_SIZE.scaled(available, Qt.AspectRatioMode.KeepAspectRatio)
        self._viewport = QRect(0, 0, size.width(), size.height())
        self._viewport.moveCenter(self.rect().center())
        sx = size.width() / DEVICE_SIZE.width()
        sy = size.height() / DEVICE_SIZE.height()
        for widget, bounds in self._controls:
            widget.setGeometry(
                self._viewport.left() + round(bounds.x() * sx),
                self._viewport.top() + round(bounds.y() * sy),
                round(bounds.width() * sx), round(bounds.height() * sy),
            )
        super().resizeEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self.window().isMaximized():
            painter.fillRect(self.rect(), QColor("#101119"))
        else:
            shadow = QRectF(self._viewport).translated(0, 4)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            for spread in range(12, 0, -1):
                painter.setPen(QPen(QColor(0, 1, 9, round(63 * 0.77 ** spread)), 2 * spread))
                painter.drawRoundedRect(shadow, 14, 14)
        painter.setViewport(self._viewport)
        painter.setWindow(0, 0, DEVICE_SIZE.width(), DEVICE_SIZE.height())
        body = rounded(QRectF(0.8, 0.8, 722.4, 424.4), 14)
        painter.save()
        painter.setClipPath(body)
        self._draw_enclosure(painter)
        painter.setOpacity(0.68)
        painter.drawTiledPixmap(QRect(0, 0, 724, 426), self._grain)
        painter.setOpacity(1)
        self._draw_bezel(painter)
        self._draw_controls_tray(painter)
        painter.restore()
        painter.setBrush(Qt.BrushStyle.NoBrush)
        edge = vertical(0, 425, (0, "#0e111c"), (0.5, "#11131a"), (1, "#020308"))
        painter.setPen(QPen(edge, 1.5))
        painter.drawPath(body)
        highlight = vertical(1, 425, (0, "#9599ae"), (0.04, "#343847"),
                             (0.5, "#191b28"), (0.95, "#101521"), (1, "#494f65"))
        painter.setPen(QPen(highlight, 0.9))
        painter.drawRoundedRect(QRectF(2, 2, 720, 422), 12, 12)

    @staticmethod
    def _draw_enclosure(painter):
        painter.fillRect(0, 0, 724, 426, vertical(
            0, 426, (0, "#14151d"), (0.3, "#292c37"), (0.8, "#11141b"), (1, "#1e212b")))
        # The title strip folds into the recessed areas behind the shoulders.
        header = QPainterPath(QPointF(5, 0))
        header.lineTo(719, 0)
        header.cubicTo(703, 4, 691, 50, 675, 85)
        header.lineTo(48, 85)
        header.cubicTo(32, 56, 21, 3, 5, 0)
        header.closeSubpath()
        painter.fillPath(header, vertical(0, 47, (0, "#353949"), (0.25, "#2c2f3a"),
                                          (0.86, "#20232e"), (1, "#11131b")))
        painter.save()
        painter.setClipPath(header, Qt.ClipOperation.IntersectClip)
        shine = QRadialGradient(475, 0, 382)
        shine.setColorAt(0, QColor(108, 120, 169, 54))
        shine.setColorAt(1, QColor(99, 104, 151, 0))
        painter.fillRect(0, 0, 724, 65, shine)
        gloss = QLinearGradient(8, 18, 40, 0)
        gloss.setColorAt(0, QColor(175, 183, 216, 0))
        gloss.setColorAt(0.29, QColor(126, 140, 171, 42))
        gloss.setColorAt(0.73, QColor(126, 140, 171, 0))
        painter.fillRect(0, 0, 72, 64, gloss)
        painter.restore()

        case = QPainterPath(QPointF(-5, 138))
        case.cubicTo(32, 72, 46, 47.5, 78, 47.5)
        case.lineTo(646, 47.5)
        case.cubicTo(680, 47.5, 692, 72, 729, 138)
        case.lineTo(729, 357)
        case.cubicTo(713, 403, 695, 423, 664, 423)
        case.lineTo(60, 423)
        case.cubicTo(29, 423, 11, 403, -5, 357)
        case.closeSubpath()

        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor("#070c19"), 10))
        painter.drawPath(case)
        blue = vertical(46, 426, (0, "#20488e"), (0.022, "#4591ff"), (0.18, "#1351db"),
                        (0.24, "#0f2455"), (0.83, "#0a1832"), (0.91, "#1044af"), (1, "#1266fa"))
        painter.setPen(QPen(blue, 8))
        painter.drawPath(case)
        # Fade the electric trim into the chrome ridge between the two shoulders.
        ridge = QLinearGradient(50, 0, 674, 0)
        for stop, opacity in ((0, 0), (0.045, 255), (0.955, 255), (1, 0)):
            ridge.setColorAt(stop, QColor(20, 22, 32, opacity))
        painter.fillRect(50, 43, 624, 8, ridge)
        painter.setPen(QPen(QColor("#040f31"), 2.4))
        painter.drawPath(case)
        graphite = vertical(47, 425, (0, "#464c61"), (0.09, "#333747"), (0.28, "#303445"),
                            (0.43, "#272a37"), (0.74, "#22252f"), (0.89, "#191b24"),
                            (1, "#1e222f"))
        painter.fillPath(case, graphite)
        painter.save()
        painter.setClipPath(case, Qt.ClipOperation.IntersectClip)
        sheen = QRadialGradient(435, 50, 435)
        sheen.setColorAt(0, QColor(133, 151, 201, 66))
        sheen.setColorAt(0.45, QColor(99, 115, 173, 15))
        sheen.setColorAt(1, QColor(95, 111, 163, 0))
        painter.fillRect(0, 0, 724, 426, sheen)
        painter.restore()
        bevel = vertical(47, 425, (0, "#b1bada"), (0.18, "#555e75"), (0.44, "#2a3041"),
                         (0.9, "#0c183a"), (1, "#43506d"))
        painter.setPen(QPen(bevel, 1.2))
        painter.drawPath(case)

    @staticmethod
    def _draw_bezel(painter):
        bezel = QPainterPath(QPointF(100, 64.5))
        bezel.lineTo(622, 64.5)
        bezel.cubicTo(634, 64.5, 639, 71, 642, 81)
        bezel.cubicTo(650, 105, 661, 157, 662, 195)
        bezel.cubicTo(663, 220, 651, 234, 632, 240)
        bezel.lineTo(91, 240)
        bezel.cubicTo(68, 235, 57, 220, 58, 195)
        bezel.cubicTo(59, 157, 70, 105, 78, 81)
        bezel.cubicTo(81, 70, 86, 64.5, 100, 64.5)
        bezel.closeSubpath()
        painter.setPen(QPen(vertical(64, 240, (0, "#636b83"), (0.2, "#202433"),
                                     (0.8, "#393d51"), (1, "#787f98")), 1.2))
        painter.setBrush(vertical(64, 239, (0, "#080b12"), (0.1, "#10141c"),
                                  (0.8, "#181b25"), (1, "#292d3c")))
        painter.drawPath(bezel)
        lip = vertical(75, 227, (0, "#040609"), (0.6, "#05070e"), (1, "#515772"))
        painter.setPen(QPen(lip, 1.5))
        painter.setBrush(QColor("#010204"))
        painter.drawRoundedRect(QRectF(84.5, 75.5, 551, 151), 9, 9)
        painter.setPen(QPen(QColor("#0d2351"), 1))
        painter.drawRoundedRect(QRectF(87, 78, 546, 146), 7, 7)
        painter.setPen(Qt.PenStyle.NoPen)
        for center in (34, 687):
            for row in range(4):
                for col in (-1, 0, 1):
                    point = QPointF(center + 9.5 * col, 145 + 9.7 * row)
                    painter.setBrush(QColor("#555c70"))
                    painter.drawEllipse(point + QPointF(0, 1), 3.5, 3.5)
                    painter.setBrush(QColor("#04060b"))
                    painter.drawEllipse(point, 3.4, 3.4)

    @staticmethod
    def _draw_controls_tray(painter):
        tray = QRectF(19.5, 239.5, 685, 93)
        edge = vertical(239, 333, (0, "#07080d"), (0.5, "#06070b"), (1, "#5a6176"))
        painter.setPen(QPen(edge, 1.4))
        painter.setBrush(vertical(240, 332, (0, "#252832"), (0.67, "#1a1c25"), (1, "#15171e")))
        painter.drawRoundedRect(tray, 31, 31)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for x, width in ((20, 218), (247, 217), (473, 230)):
            ridge = QPainterPath(QPointF(x, 316))
            ridge.lineTo(x, 266)
            ridge.quadTo(x, 241, x + 25, 241)
            ridge.lineTo(x + width - 26, 241)
            ridge.quadTo(x + width, 241, x + width, 263)
            highlight = vertical(241, 316, (0, "#5a6073"), (0.22, "#303341"),
                                 (0.8, "#292d3c"), (1, "#191c23"))
            painter.setPen(QPen(highlight, 1))
            painter.drawPath(ridge.translated(1, 0))
            shadow = vertical(241, 316, (0, "#21222b"), (0.42, "#090b11"),
                              (0.87, "#08090f"), (1, "#191c23"))
            painter.setPen(QPen(shadow, 1.1))
            painter.drawPath(ridge)


class HandheldDisplay(QWidget):
    """The screen doubles as the video picker and drop target."""

    file_dropped = pyqtSignal(str)
    clicked = pyqtSignal()
    _TITLE_RECT = QRectF(190, 21, 342, 32)
    _DETAIL_RECT = QRectF(191, 65, 340, 27)
    _SCROLL_SPEED = 40  # logical display pixels per second
    _SCROLL_HOLD = 1.0  # pause on the beginning of the name on each pass

    def __init__(self):
        super().__init__()
        self.setAcceptDrops(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAccessibleName("Source video display")
        self._drag_active = False
        self._scroll_clock = QElapsedTimer()
        self._scroll_timer = QTimer(self)
        self._scroll_timer.setInterval(33)
        self._scroll_timer.timeout.connect(self._update_filename)
        self._strip_key = None
        self._strip = QPixmap()
        self._wallpaper = QPixmap()
        self.set_idle()

    def set_idle(self):
        self._show("idle", "Drop a video here", "Click to browse for a file")

    def set_file_info(self, file_name, resolution, duration, details):
        self._show("video", file_name, resolution, duration)
        self.setToolTip(details)
        self.setAccessibleDescription(details)

    def set_download(self, percent):
        self._show("setup", "Downloading FFmpeg…", f"{percent}%")

    def set_done(self, output_file):
        self._show("done", "Conversion complete", Path(output_file).name)
        self.setToolTip(output_file)

    def set_error(self, message):
        self._show("error", "Unable to continue", message)

    def _show(self, mode, title, detail, duration=""):
        self._mode = mode
        self._title = title
        self._detail = detail
        self._duration = duration
        description = f"{title}\n{detail}"
        self.setAccessibleDescription(description)
        self.setToolTip(description)
        self._restart_scroll()
        self.update()

    def _restart_scroll(self):
        if self.isVisible() and self._mode in ("video", "done"):
            self._scroll_clock.start()
            self._scroll_timer.start()
        else:
            self._scroll_timer.stop()

    def showEvent(self, event):
        super().showEvent(event)
        self._restart_scroll()

    def hideEvent(self, event):
        self._scroll_timer.stop()
        super().hideEvent(event)

    def _update_filename(self):
        rect = self._TITLE_RECT if self._mode == "video" else self._DETAIL_RECT
        sx, sy = self.width() / 546, self.height() / 146
        self.update(QRectF(rect.x() * sx, rect.y() * sy, rect.width() * sx,
                           rect.height() * sy).toAlignedRect())

    def _draw_filename(self, painter, rect, name, height):
        density = max(1.0, painter.deviceTransform().m11())
        key = (name, height, density)
        if key != self._strip_key:
            self._strip = filename_strip(name, height, density)
            self._strip_key = key
        size = self._strip.deviceIndependentSize()
        spacing = max(size.width(), rect.width()) + 32
        cycle = self._SCROLL_HOLD + spacing / self._SCROLL_SPEED
        elapsed = self._scroll_clock.elapsed() / 1000 if self._scroll_clock.isValid() else 0
        offset = max(0, elapsed % cycle - self._SCROLL_HOLD) * self._SCROLL_SPEED
        start = rect.left() - offset
        top = rect.center().y() - size.height() / 2
        painter.save()
        painter.setClipRect(rect, Qt.ClipOperation.IntersectClip)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.drawPixmap(QPointF(start, top), self._strip)
        if start + spacing < rect.right():
            painter.drawPixmap(QPointF(start + spacing, top), self._strip)
        painter.restore()

    def paintEvent(self, event):
        painter = widget_painter(self)
        screen = rounded(QRectF(0, 0, 546, 146), 6)
        painter.setClipPath(screen)
        # The glass and waves stay stationary behind the moving transparent strip.
        pixel_size = self.size() * self.devicePixelRatioF()
        if self._wallpaper.size() != pixel_size:
            self._wallpaper = QPixmap(pixel_size)
            background = QPainter(self._wallpaper)
            background.setWindow(0, 0, 546, 146)
            draw_wallpaper(background)
            background.end()
        painter.drawPixmap(QRectF(0, 0, 546, 146), self._wallpaper, QRectF(self._wallpaper.rect()))
        if self._mode == "error":
            painter.fillRect(0, 0, 546, 146, QColor(2, 9, 29, 160))
        self._draw_film(painter)
        painter.setPen(QPen(QColor("#3a4d79"), 1))
        painter.drawLine(166, 23, 166, 125)

        painter.setFont(font(23, True))
        painter.setPen(QColor("#f2f3ff"))
        title_rect = self._TITLE_RECT
        if self._mode == "video":
            self._draw_filename(painter, title_rect, self._title, 22)
        else:
            title = painter.fontMetrics().elidedText(self._title, Qt.TextElideMode.ElideMiddle, 341)
            painter.drawText(title_rect, LEFT, title)
        painter.setFont(font(17))
        painter.setPen(QColor("#eef1ff"))
        if self._mode == "video":
            painter.drawText(QRectF(228, 64, 301, 25), LEFT, self._detail)
            painter.drawText(QRectF(228, 94, 301, 25), LEFT, self._duration)
            self._draw_info_icons(painter)
        elif self._mode == "done":
            self._draw_filename(painter, self._DETAIL_RECT, self._detail, 20)
        elif self._mode == "error":
            painter.setPen(QColor("#ffd0bb"))
            painter.setFont(font(14))
            flags = int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop) | int(Qt.TextFlag.TextWordWrap)
            painter.drawText(QRectF(191, 59, 339, 78), flags, self._detail)
        else:
            line = painter.fontMetrics().elidedText(self._detail, Qt.TextElideMode.ElideMiddle, 338)
            painter.drawText(QRectF(191, 65, 340, 27), LEFT, line)
        keyboard_focus = self.hasFocus() and self.window().testAttribute(Qt.WidgetAttribute.WA_KeyboardFocusChange)
        if self._drag_active or keyboard_focus:
            painter.setPen(QPen(QColor("#72acff"), 2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(screen)

    @staticmethod
    def _draw_film(painter):
        painter.setPen(QPen(QColor("#8094d1"), 0.7))
        painter.setBrush(vertical(44, 103, (0, "#516aaa"), (0.5, "#415f9e"), (1, "#38559a")))
        film = rounded(QRectF(50, 44.5, 90, 58), 3)
        film.addRoundedRect(QRectF(66, 49, 58, 49), 1, 1)
        for x in (53.5, 128):
            for row in range(4):
                film.addRoundedRect(QRectF(x, 49 + 13.5 * row, 8, 8.5), 0.8, 0.8)
        painter.drawPath(film)
        play = QPainterPath(QPointF(88, 64))
        play.quadTo(89, 62, 91, 64)
        play.lineTo(105, 72)
        play.quadTo(107, 73.5, 105, 75)
        play.lineTo(91, 84)
        play.quadTo(88, 85.5, 88, 82)
        play.closeSubpath()
        painter.setBrush(QColor("#4d69ae"))
        painter.drawPath(play)

    @staticmethod
    def _draw_info_icons(painter):
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor("#9babdf"), 1.7, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawRoundedRect(QRectF(194.5, 69, 20, 13), 0.7, 0.7)
        painter.drawLine(205, 82, 205, 86)
        painter.drawLine(200, 86, 209, 86)
        painter.drawEllipse(QPointF(204.5, 107), 10, 10)
        painter.drawLine(204, 101, 204, 107)
        painter.drawLine(204, 107, 209, 109)

    def mouseReleaseEvent(self, event):
        inside = self.rect().contains(event.position().toPoint())
        if self.isEnabled() and event.button() == Qt.MouseButton.LeftButton and inside:
            self.clicked.emit()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def mousePressEvent(self, event):
        if self.isEnabled() and event.button() == Qt.MouseButton.LeftButton:
            event.accept()
            return
        super().mousePressEvent(event)

    def keyPressEvent(self, event):
        if self.isEnabled() and event.key() in (Qt.Key.Key_Space, Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.clicked.emit()
            event.accept()
            return
        super().keyPressEvent(event)

    @staticmethod
    def _dropped_file(mime_data):
        for url in mime_data.urls():
            if url.isLocalFile():
                candidate = Path(url.toLocalFile())
                if candidate.is_file():
                    return str(candidate)
        return ""

    def dragEnterEvent(self, event):
        if self.isEnabled() and self._dropped_file(event.mimeData()):
            self._drag_active = True
            self.update()
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self._drag_active = False
        self.update()
        event.accept()

    def dropEvent(self, event):
        self._drag_active = False
        self.update()
        path = self._dropped_file(event.mimeData()) if self.isEnabled() else ""
        if path:
            self.file_dropped.emit(path)
            event.acceptProposedAction()
        else:
            event.ignore()


def media_time(seconds):
    hours, remainder = divmod(int(seconds), 3600)
    minutes, seconds = divmod(remainder, 60)
    prefix = f"{hours:02d}:" if hours else ""
    return f"{prefix}{minutes:02d}:{seconds:02d}"


class HandheldProgressBar(QWidget):
    """Status, encoded media time and illuminated progress track."""

    def __init__(self):
        super().__init__()
        self._status = "Ready"
        self._percent = 0
        self._time = ""
        self._compact = False
        self.setAccessibleName("Conversion progress")

    def set_compact(self, compact):
        self._compact = compact
        self.update()

    def set_status(self, status):
        self._status = status
        self._refresh()

    def setValue(self, percent):
        self._percent = max(0, min(100, percent))
        self._refresh()

    def value(self):
        return self._percent

    def set_position(self, current, total):
        self._time = f"{media_time(current)} / {media_time(total)}" if total else ""
        self._refresh()

    def _refresh(self):
        self.setAccessibleDescription(f"{self._status} {self._percent}% {self._time}")
        self.update()

    def paintEvent(self, event):
        painter = widget_painter(self)
        painter.setFont(font(15))
        painter.setPen(QColor("#f5f6fc"))
        painter.drawText(QRectF(20, 4, 300, 23), LEFT, self._status)
        status_width = QFontMetricsF(painter.font()).horizontalAdvance(self._status)
        painter.drawText(QRectF(34 + status_width, 4, 64, 23), LEFT, f"{self._percent}%")

        # Reserve enough space for two hour-long timestamps when needed.
        painter.setFont(font(14))
        painter.setPen(QColor("#d5dbef"))
        time_width = max(86, QFontMetricsF(painter.font()).horizontalAdvance(self._time))
        if self._compact:
            width = 217
        else:
            painter.drawText(QRectF(427 - time_width, 28, time_width + 3, 22), LEFT, self._time)
            width = 390 - time_width
        track = QRectF(20, 34, width, 13)
        painter.setPen(QPen(QColor("#4c5672"), 1))
        painter.setBrush(QColor("#060916"))
        painter.drawRoundedRect(track.adjusted(-1, -1, 1, 1), 7, 7)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(vertical(35, 46, (0, "#192a4c"), (0.5, "#253457"), (1, "#203150")))
        painter.drawRoundedRect(track.adjusted(0, 1, 0, -1), 5, 5)
        if not self._percent:
            return

        filled = QRectF(21, 35, (width - 2) * self._percent / 100, 11)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for spread in range(14, 0, -1):
            alpha = round(70 * 0.74 ** spread)
            painter.setPen(QPen(QColor(0, 78, 255, alpha), spread * 2))
            painter.drawRoundedRect(filled, 5, 5)
        painter.setPen(QPen(QColor("#63d8ff"), 1))
        painter.setBrush(vertical(35, 46, (0, "#3dceff"), (0.3, "#0caafe"), (0.65, "#109ffe"),
                                  (0.9, "#1cb9ff"), (1, "#80efff")))
        painter.drawRoundedRect(filled, 5, 5)
