"""Transparent ink and camera preview for Windows and Linux.

The macOS build uses AppKit. This Qt layer is the same job everywhere else:
a click-through window above the browser, plus a small camera preview.
"""

import cv2
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QWidget


def _app():
    existing = QApplication.instance()
    if existing is not None:
        return existing
    return QApplication([])


def pump_events():
    application = QApplication.instance()
    if application is not None:
        application.processEvents()


def _top_flags():
    return (
        Qt.WindowType.FramelessWindowHint
        | Qt.WindowType.WindowStaysOnTopHint
        | Qt.WindowType.Tool
        | Qt.WindowType.WindowTransparentForInput
    )


class _InkWidget(QWidget):
    def __init__(self, ink):
        super().__init__()
        self.ink = ink
        self.setWindowFlags(_top_flags())
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.show()

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(QColor(225, 29, 46, 245), 7)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        width = max(1, self.width())
        height = max(1, self.height())
        strokes = list(self.ink.strokes)
        if len(self.ink.current) >= 2:
            strokes.append(self.ink.current)
        for stroke in strokes:
            for start, end in zip(stroke, stroke[1:]):
                painter.drawLine(
                    int(start[0] * width),
                    int(start[1] * height),
                    int(end[0] * width),
                    int(end[1] * height),
                )
        laser = self.ink.laser
        if laser is None:
            painter.end()
            return
        center = QPoint(int(laser[0] * width), int(laser[1] * height))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(225, 29, 46, 70))
        painter.drawEllipse(center, 26, 26)
        painter.setBrush(QColor(225, 29, 46))
        painter.drawEllipse(center, 8, 8)
        painter.end()


class ScreenInk:
    """Full-screen transparent layer. Strokes use camera coordinates, 0 to 1."""

    def __init__(self):
        _app()
        self.strokes = []
        self.current = []
        self.laser = None
        self._smooth = None
        self.widget = _InkWidget(self)
        self.place(None)

    def place(self, _area):
        screen = QApplication.primaryScreen()
        if screen is None or self.widget is None:
            return
        self.widget.setGeometry(screen.geometry())
        self.widget.raise_()
        self.widget.show()

    def pen_move(self, nx, ny):
        point = self._point(nx, ny)
        if self.current and _far(self.current[-1], point) < 0.002:
            return
        self.current.append(point)
        self.laser = None

    def pen_up(self):
        if len(self.current) >= 2:
            self.strokes.append(self.current)
            if len(self.strokes) > 40:
                del self.strokes[:-40]
        self.current = []
        self._smooth = None

    def set_laser(self, nx, ny):
        self.laser = self._point(nx, ny)

    def hide_laser(self):
        self.laser = None

    def undo(self):
        if self.current:
            self.current = []
            self._smooth = None
        elif self.strokes:
            self.strokes.pop()

    def clear(self):
        self.strokes = []
        self.current = []
        self.laser = None
        self._smooth = None

    def flush(self):
        if self.widget is None:
            return
        self.widget.raise_()
        self.widget.update()

    def close(self):
        if self.widget is not None:
            self.widget.close()
            self.widget = None

    def _point(self, nx, ny):
        x = min(1.0, max(0.0, float(nx)))
        y = min(1.0, max(0.0, float(ny)))
        if self._smooth is None:
            self._smooth = [x, y]
        else:
            self._smooth[0] += (x - self._smooth[0]) * 0.5
            self._smooth[1] += (y - self._smooth[1]) * 0.5
        return (self._smooth[0], self._smooth[1])


class PreviewPanel:
    def __init__(self, width, height):
        _app()
        self.width = int(width)
        self.height = int(height)
        self.label = QLabel()
        self.label.setWindowFlags(_top_flags())
        self.label.setFixedSize(self.width, self.height)
        self.label.setStyleSheet("background: black;")
        self.label.show()

    def show(self, bgr):
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        height, width, _channels = rgb.shape
        image = QImage(rgb.data, width, height, width * 3, QImage.Format.Format_RGB888)
        self.label.setPixmap(QPixmap.fromImage(image.copy()))

    def place(self, _area):
        screen = QApplication.primaryScreen()
        if screen is None:
            return
        bounds = screen.availableGeometry()
        x = bounds.x() + bounds.width() - self.width - 18
        y = bounds.y() + bounds.height() - self.height - 18
        self.label.move(max(bounds.x(), x), max(bounds.y(), y))
        self.label.raise_()
        self.label.show()

    def close(self):
        self.label.close()


def _far(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
