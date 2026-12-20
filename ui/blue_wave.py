"""Vector-drawn cobalt wallpaper for the handheld display."""

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen, QRadialGradient


WIDTH = 546
HEIGHT = 146


def _ambient_light(painter, x, y, radius_x, radius_y, stops):
    """Lay a soft elliptical light over the dark display background."""
    painter.save()
    painter.translate(x, y)
    painter.scale(radius_x, radius_y)
    gradient = QRadialGradient(0, 0, 1)
    for position, rgba in stops:
        gradient.setColorAt(position, QColor(*rgba))
    painter.fillRect(QRectF(-1, -1, 2, 2), gradient)
    painter.restore()


def _gradient(stops):
    gradient = QLinearGradient(0, 0, WIDTH, 0)
    for x, color in stops:
        gradient.setColorAt(x / WIDTH, color)
    return gradient


def _draw_glow(painter, path, intensity):
    """Add finely graduated strokes to create the luminous blue halo."""
    for width, alpha, green in (
        (60, 4, 35), (52, 5, 35), (46, 6, 36), (40, 8, 37),
        (34, 10, 41), (28, 13, 45), (23, 16, 49), (19, 20, 52),
        (15, 23, 57), (12, 25, 64), (9, 30, 73), (6, 35, 90),
        (4, 43, 110), (2, 54, 133),
    ):
        glow = _gradient([
            (x, QColor(0, green, 255, round(alpha * strength)))
            for x, strength in intensity
        ])
        painter.setPen(QPen(glow, width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawPath(path)


def _draw_core(painter, path, colors):
    painter.setPen(QPen(_gradient([(x, QColor(color)) for x, color in colors]), 1.45,
                        Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawPath(path)


def draw_wallpaper(painter: QPainter):
    """Paint a 546×146 dark-blue field and its three intertwining light waves.

    The caller can scale or clip the drawing to any display rectangle.
    """
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setClipRect(QRectF(0, 0, WIDTH, HEIGHT), Qt.ClipOperation.IntersectClip)

    base = QLinearGradient(0, 0, 0, HEIGHT)
    base.setColorAt(0, QColor("#07132d"))
    base.setColorAt(0.52, QColor("#06142e"))
    base.setColorAt(1, QColor("#061939"))
    painter.fillRect(QRectF(0, 0, WIDTH, HEIGHT), base)

    _ambient_light(painter, 53, 65, 146, 115, (
        (0, (2, 35, 89, 145)), (0.56, (2, 31, 78, 82)), (1, (2, 31, 78, 0)),
    ))
    _ambient_light(painter, 346, 4, 170, 87, (
        (0, (0, 46, 130, 162)), (0.48, (1, 37, 97, 110)), (1, (1, 37, 97, 0)),
    ))
    _ambient_light(painter, 12, 139, 155, 74, (
        (0, (0, 36, 124, 153)), (0.52, (1, 33, 100, 86)), (1, (1, 33, 100, 0)),
    ))
    _ambient_light(painter, 287, 146, 205, 63, (
        (0, (0, 46, 150, 160)), (0.55, (0, 31, 90, 80)), (1, (0, 31, 90, 0)),
    ))
    _ambient_light(painter, 470, 76, 148, 71, (
        (0, (0, 42, 148, 128)), (0.53, (0, 34, 119, 72)), (1, (0, 34, 119, 0)),
    ))

    # The rear wave climbs gently, then bends behind the brighter crossing.
    rear = QPainterPath(QPointF(225, 159))
    rear.cubicTo(287, 152, 332, 120, 365, 106)
    rear.cubicTo(399, 91, 430, 77.5, 460, 73.2)
    rear.cubicTo(496, 68, 524, 74, 552, 82)

    # The low wave touches the bottom edge before sweeping upward on the right.
    low = QPainterPath(QPointF(-6, 117))
    low.cubicTo(20, 132.4, 49, 144, 80, 144.8)
    low.cubicTo(128, 145.2, 185, 145.2, 231, 145.3)
    low.cubicTo(267, 145, 290, 138.2, 319, 135.1)
    low.cubicTo(349, 133, 376, 131, 401, 125.3)
    low.cubicTo(449, 119, 479, 99.1, 519, 99)
    low.cubicTo(532, 98.8, 541, 99.6, 552, 103)

    # The steep crest passes through the low wave and arcs to the top right.
    crest = QPainterPath(QPointF(239, 156))
    crest.cubicTo(275, 151, 315, 154, 350, 136)
    crest.cubicTo(379, 127.5, 411, 105.3, 440, 84.8)
    crest.cubicTo(473, 62.6, 504, 53.4, 530, 53)
    crest.cubicTo(540, 52.8, 547, 54, 552, 54)

    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Plus)
    _draw_glow(painter, rear, (
        (0, 0), (255, 0), (310, 0.23), (365, 0.2), (410, 0.31),
        (445, 0.47), (460, 0.75), (483, 0.61), (520, 0.27), (546, 0.12),
    ))
    _draw_glow(painter, low, (
        (0, 0.43), (37, 0.48), (67, 0.60), (105, 0.30), (158, 0.26),
        (216, 0.4), (260, 1), (330, 1), (390, 0.84), (438, 0.48),
        (495, 0.29), (546, 0.20),
    ))
    _draw_glow(painter, crest, (
        (0, 0), (250, 0), (318, 0.34), (351, 0.53), (389, 0.81),
        (421, 1), (450, 1), (465, 0.97), (490, 0.56), (520, 0.23), (546, 0.12),
    ))

    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
    _draw_core(painter, rear, (
        (0, "#00358c"), (309, "#044bbe"), (360, "#0644b8"), (401, "#0043c4"),
        (435, "#0057e7"), (460, "#96f5ff"), (482, "#2496ff"),
        (510, "#0752e4"), (546, "#093b9c"),
    ))
    _draw_core(painter, low, (
        (0, "#0c65df"), (38, "#229dff"), (67, "#86e7ff"), (87, "#1466eb"),
        (133, "#0846a4"), (212, "#0f51d5"), (250, "#39baff"), (270, "#9af3ff"),
        (290, "#c6faff"), (340, "#b7faff"), (375, "#89eaff"), (407, "#42aaff"),
        (447, "#066bff"), (490, "#0450e7"), (520, "#0b57e8"), (546, "#0948ca"),
    ))
    _draw_core(painter, crest, (
        (0, "#0646b4"), (310, "#094cff"), (350, "#1da1ff"), (386, "#1c94ff"),
        (400, "#239fff"), (420, "#bcfaff"), (430, "#c4faff"), (440, "#65dcff"),
        (460, "#c1fbff"), (477, "#159bff"), (493, "#0662ff"),
        (515, "#0750d1"), (546, "#073cba"),
    ))
    painter.restore()
