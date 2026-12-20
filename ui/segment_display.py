"""Sixteen-segment lettering for filenames on the handheld display."""

from math import ceil, hypot
from itertools import groupby
from unicodedata import bidirectional

from PyQt6.QtCore import QRectF, QRegularExpression, Qt
from PyQt6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPainterPath, QPen, QPixmap


# Each letter names one electrode. The two halves of each horizontal bar
# and the six spokes around the center give the display its starburst shape.
#
#      a   b
#    h k l m c
#      i   j
#    g n o p d
#      f   e
_EDGES = {
    "a": (1, 1, 7, 1),   "b": (7, 1, 13, 1),
    "c": (13, 1, 13, 10), "d": (13, 10, 13, 19),
    "e": (7, 19, 13, 19), "f": (1, 19, 7, 19),
    "g": (1, 10, 1, 19),  "h": (1, 1, 1, 10),
    "i": (1, 10, 7, 10),  "j": (7, 10, 13, 10),
    "k": (1, 1, 7, 10),   "l": (7, 1, 7, 10),  "m": (13, 1, 7, 10),
    "n": (1, 19, 7, 10),  "o": (7, 10, 7, 19), "p": (7, 10, 13, 19),
}

_LETTERS = {
    "A": "abcdghij", "B": "abcdefjlo", "C": "abefgh", "D": "abcdeflo",
    "E": "abefghij", "F": "abghij", "G": "abdefghj", "H": "cdghij",
    "I": "abeflo", "J": "cdefg", "K": "ghimp", "L": "efgh",
    "M": "cdghkm", "N": "cdghkp", "O": "abcdefgh", "P": "abcghij",
    "Q": "abcdefghp", "R": "abcghijp", "S": "abdefhij", "T": "ablo",
    "U": "cdefgh", "V": "ghmn", "W": "cdghnp", "X": "kmnp",
    "Y": "kmo", "Z": "abefmn",
    "0": "abcdefghmn", "1": "cd", "2": "abcefgij", "3": "abcdefij",
    "4": "cdhij", "5": "abdefhij", "6": "abdefghij", "7": "abcd",
    "8": "abcdefghij", "9": "abcdefhij",
    "[": "afgh", "]": "bcde", "-": "ij", "_": "ef", "+": "ijlo",
    "=": "efij", "/": "mn", "\\": "kp", "|": "lo", "*": "ijklmnop",
}


def _segment(x1, y1, x2, y2):
    """A tapered bar with a small gap at each junction."""
    length = hypot(x2 - x1, y2 - y1)
    dx, dy = (x2 - x1) / length, (y2 - y1) / length
    path = QPainterPath()
    for index, (along, across) in enumerate((
        (0.46, 0), (1.25, -0.86), (length - 1.25, -0.86),
        (length - 0.46, 0), (length - 1.25, 0.86), (1.25, 0.86),
    )):
        x = x1 + along * dx - across * dy
        y = y1 + along * dy + across * dx
        if index == 0:
            path.moveTo(x, y)
        else:
            path.lineTo(x, y)
    path.closeSubpath()
    return path


def _glyph(segments):
    path = QPainterPath()
    for segment in segments:
        path.addPath(_BARS[segment])
    return path


_BARS = {name: _segment(*edge) for name, edge in _EDGES.items()}
_UNLIT = _glyph(_EDGES)
_GLYPHS = {letter: _glyph(segments) for letter, segments in _LETTERS.items()}
# The increment sign and capital delta are common stylized filename characters.
# Keep the triangular outline distinct from the crossbar in a Latin A.
_triangle = _glyph("ef")
for edge in ((1, 19, 4, 10), (4, 10, 7, 1), (7, 1, 10, 10), (10, 10, 13, 19)):
    _triangle.addPath(_segment(*edge))
_GLYPHS["∆"] = _GLYPHS["Δ"] = _triangle
_ADVANCES = {".": 5, " ": 8, "(": 8, ")": 8, "…": 13}
_GRAPHEME = QRegularExpression(r"\X")


def _cells(text, metrics):
    # Keep combining accents and multi-codepoint emoji in the same cell.
    matches = _GRAPHEME.globalMatch(text)
    while matches.hasNext():
        ch = matches.next().captured()
        if ch.isascii():
            ch = ch.upper()
        if ch in _GLYPHS or ch in (".", "…", " "):
            yield ch, _ADVANCES.get(ch, 16), True
        else:
            yield ch, max(1, metrics.horizontalAdvance(ch)), False




def filename_strip(name, height, density):
    """Render the complete readout once at the screen's current pixel density."""
    light = QColor("#a6efff")
    face = QFont("Segoe UI")
    # Let Qt order bidirectional text. Other names can mix LEDs and native glyphs.
    native = any(bidirectional(ch) in {"R", "AL", "RLE", "RLO", "RLI"} for ch in name)
    scale = height / 20
    cell_scale = 0.82 * scale
    face.setPixelSize(height if native else 20)
    metrics = QFontMetricsF(face)
    cells = [] if native else list(_cells(name, metrics))
    width = metrics.horizontalAdvance(name) if native else sum(cell[1] for cell in cells) * cell_scale
    bounds = QRectF(0, 0, ceil(width) + 4, height + 8)
    strip = QPixmap(ceil(bounds.width() * density), ceil(bounds.height() * density))
    strip.setDevicePixelRatio(density)
    strip.fill(Qt.GlobalColor.transparent)
    painter = QPainter(strip)
    painter.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
    painter.setFont(face)
    if native:
        painter.setPen(light)
        painter.drawText(bounds, Qt.AlignmentFlag.AlignCenter, name)
        painter.end()
        return strip

    painter.translate(2, 4)
    painter.scale(cell_scale, scale)
    for segmented, group in groupby(cells, key=lambda cell: cell[2]):
        if not segmented:
            run = list(group)
            width = sum(cell[1] for cell in run)
            painter.setPen(light)
            painter.drawText(QRectF(0, -2, width, 24), Qt.AlignmentFlag.AlignCenter,
                             "".join(cell[0] for cell in run))
            painter.translate(width, 0)
            continue
        for ch, advance, _ in group:
            if ch in _GLYPHS:
                if ch.isalnum():
                    painter.fillPath(_UNLIT, QColor(75, 166, 205, 27))
                glyph = _GLYPHS[ch]
                painter.strokePath(glyph, QPen(QColor(4, 17, 40, 185), 2.4))
                painter.strokePath(glyph, QPen(QColor(44, 192, 255, 38), 1.3))
                painter.fillPath(glyph, light)
            elif ch in (".", "…"):
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(light)
                for x in ((1, 5, 9) if ch == "…" else (1,)):
                    painter.drawRoundedRect(QRectF(x, 17, 2.4, 2.4), 0.5, 0.5)
            painter.translate(advance, 0)
    painter.end()
    return strip
