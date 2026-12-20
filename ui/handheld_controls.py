"""Native Qt controls with the handheld's recessed and illuminated finishes."""

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainterPath, QPen
from PyQt6.QtWidgets import QComboBox, QPushButton, QWidget

from ui.handheld_skin import CENTER, LEFT, font, vertical, widget_painter


class TitleBar(QWidget):
    def __init__(self):
        super().__init__()
        self._offset = None

    def paintEvent(self, event):
        painter = widget_painter(self)
        painter.setFont(font(20, True))
        painter.setPen(QColor("#f7f8ff"))
        painter.drawText(QRectF(59, 0, 430, 44), LEFT, self.window().windowTitle())

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and not self.window().isMaximized():
            handle = self.window().windowHandle()
            if not handle or not handle.startSystemMove():
                self._offset = event.globalPosition().toPoint() - self.window().pos()

    def mouseMoveEvent(self, event):
        if self._offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.window().move(event.globalPosition().toPoint() - self._offset)

    def mouseReleaseEvent(self, event):
        self._offset = None

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.window().toggle_maximized()


class WindowButton(QPushButton):
    def __init__(self, action, callback):
        super().__init__()
        self.action = action
        self.setAccessibleName(action)
        self.setToolTip(action)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.clicked.connect(callback)

    def paintEvent(self, event):
        painter = widget_painter(self)
        if self.underMouse():
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#b0394b" if self.action == "Close" else "#485068"))
            painter.drawRoundedRect(QRectF(4, 5, 40, 34), 6, 6)
        painter.setPen(QPen(QColor("#edf0fc"), 1.45))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if self.action == "Minimize":
            painter.drawLine(17, 23, 30, 23)
        elif self.action == "Close":
            painter.drawLine(18, 17, 30, 29)
            painter.drawLine(30, 17, 18, 29)
        elif self.window().isMaximized():
            painter.drawRect(QRectF(21, 16, 10, 10))
            painter.setBrush(QColor("#303343"))
            painter.drawRect(QRectF(17, 20, 10, 10))
        else:
            painter.drawRect(QRectF(18, 17, 12, 12))


def _shadow(painter, rect, radius):
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for spread, opacity in ((6, 13), (4, 23), (2.5, 42), (1, 100)):
        painter.setPen(QPen(QColor(0, 0, 7, opacity), 2 * spread))
        painter.drawRoundedRect(rect.translated(0, 2), radius, radius)


def _folder(painter, x, y):
    outline = QPainterPath(QPointF(x + 1, y))
    outline.lineTo(x + 7, y)
    outline.lineTo(x + 10, y + 3)
    outline.lineTo(x + 19, y + 3)
    outline.quadTo(x + 21, y + 3, x + 21, y + 5)
    outline.lineTo(x + 21, y + 14)
    outline.quadTo(x + 21, y + 16, x + 19, y + 16)
    outline.lineTo(x + 1, y + 16)
    outline.quadTo(x, y + 16, x, y + 14)
    outline.lineTo(x, y + 2)
    outline.quadTo(x, y, x + 1, y)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor("#d0daf7"), 1.5))
    painter.drawPath(outline)


def _draw_field(widget, label, text, folder=False):
    painter = widget_painter(widget)
    rect = QRectF(7.5, 28, widget.design_size.width() - 15, 38)
    painter.setFont(font(14))
    painter.setPen(QColor("#d9dff2"))
    painter.drawText(QRectF(8, 1, rect.width(), 22), LEFT, label)
    _shadow(painter, rect, 7)
    outline = vertical(28, 66, (0, "#687392"), (0.6, "#44516a"), (1, "#303a55"))
    if widget.isEnabled() and (widget.underMouse() or widget.hasFocus()):
        outline = QColor("#719ee5")
    painter.setPen(QPen(outline, 1.1))
    background = vertical(28, 66, (0, "#373e54"), (0.42, "#2b3144"),
                          (0.82, "#232a3d"), (1, "#252b3b"))
    if folder and widget.isDown():
        background = QColor("#1b2232")
    painter.setBrush(background)
    painter.drawRoundedRect(rect, 7, 7)
    if folder:
        _folder(painter, 21.5, 39)
    text_rect = rect.adjusted(51 if folder else 12, 0, -30, 0)
    painter.setFont(font(15))
    painter.setPen(QColor("#f5f7ff" if widget.isEnabled() else "#d4daec"))
    shown = painter.fontMetrics().elidedText(text, Qt.TextElideMode.ElideMiddle, int(text_rect.width()))
    painter.drawText(text_rect, LEFT, shown)

    x = rect.right() - 16
    painter.setPen(QPen(QColor("#d4dced"), 1.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawLine(QPointF(x - 5, 45), QPointF(x, 49.5))
    painter.drawLine(QPointF(x, 49.5), QPointF(x + 5, 45))


class FolderButton(QPushButton):
    def __init__(self, label, text):
        super().__init__(text)
        self._label = label
        self.setAccessibleName(label)

    def paintEvent(self, event):
        _draw_field(self, self._label, self.text(), folder=True)


class PresetSelector(QComboBox):
    """Use compact names on the panel and show full codec names in the menu."""

    def __init__(self, presets):
        super().__init__()
        self.setAccessibleName("Conversion preset")
        self.addItems(list(presets))
        self.setToolTip(self.currentText())
        self.currentTextChanged.connect(self.setToolTip)

    def showPopup(self):
        view = self.view()
        view.ensurePolished()
        widest = max(view.fontMetrics().horizontalAdvance(self.itemText(i)) for i in range(self.count()))
        view.setMinimumWidth(widest + 45)
        super().showPopup()

    def paintEvent(self, event):
        name = self.currentText()
        if name == "PSP-3000 H.264 (Recommended)":
            name = "PSP Standard"
        _draw_field(self, "Preset", name)


class ActionButton(QPushButton):
    def __init__(self, text, callback, symbol=None):
        super().__init__(text)
        self._symbol = symbol
        self.clicked.connect(callback)

    def paintEvent(self, event):
        painter = widget_painter(self)
        rect = QRectF(9, 8, self.design_size.width() - 18, 52)
        _shadow(painter, rect, 13)
        painter.setPen(QPen(QColor("#030817"), 2))
        painter.setBrush(QColor("#081233"))
        painter.drawRoundedRect(rect.adjusted(-0.8, -0.8, 0.8, 1), 14, 14)
        blue = vertical(8, 60, (0, "#118dff"), (0.22, "#0a69fc"), (0.48, "#0146e0"),
                        (0.65, "#0039c2"), (0.94, "#003ac5"), (1, "#002aaa"))
        if not self.isEnabled():
            blue = vertical(8, 60, (0, "#214987"), (1, "#0f285e"))
        elif self.isDown():
            blue = QColor("#063eaf")
        elif self.underMouse():
            blue = vertical(8, 60, (0, "#269dff"), (0.5, "#095bf5"), (1, "#0645d1"))
        painter.setBrush(blue)
        rim = vertical(8, 60, (0, "#8ce3ff"), (0.28, "#116bf9"), (1, "#0635a9"))
        painter.setPen(QPen(QColor("#b7edff") if self.hasFocus() else rim, 1.3))
        painter.drawRoundedRect(rect, 12, 12)

        painter.setFont(font(20, True))
        symbol_width = 27 if self._symbol else 0
        if painter.fontMetrics().horizontalAdvance(self.text()) + symbol_width > rect.width() - 24:
            painter.setFont(font(17, True))
        painter.setPen(QColor("#f8fbff" if self.isEnabled() else "#b2c4e2"))
        if self._symbol:
            text_width = painter.fontMetrics().horizontalAdvance(self.text())
            x = rect.center().x() - (text_width + 27) / 2
            painter.drawText(rect.translated(13, -1.5), CENTER, self.text())
            painter.setBrush(painter.pen().color())
            painter.setPen(Qt.PenStyle.NoPen)
            if self._symbol == "play":
                triangle = QPainterPath(QPointF(x, 26))
                triangle.lineTo(x + 14, 34)
                triangle.lineTo(x, 42)
                triangle.closeSubpath()
                painter.drawPath(triangle)
            else:
                painter.drawRoundedRect(QRectF(x, 27, 14, 14), 1.8, 1.8)
        else:
            painter.drawText(rect, CENTER, self.text())
