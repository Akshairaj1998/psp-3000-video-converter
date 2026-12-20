"""
main.py — Pocket Video Converter
Entry point for the application.
"""

import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt

from ui.main_window import MainWindow, apply_stylesheet

# Retain the Windows identity across upgrades from the earlier product name.
APP_USER_MODEL_ID = "PSPConverter.VideoConverter"


def main():
    # Share the application's identity with the Windows installer shortcuts.
    if sys.platform == "win32":
        from ctypes import windll
        windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)

    # Enable high-DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Pocket Video Converter")
    app.setOrganizationName("Pocket Video Converter")
    app.setApplicationVersion("1.0.3")
    app_icon = QIcon(str(Path(__file__).resolve().parent / "assets" / "video-loop.ico"))
    app.setWindowIcon(app_icon)

    # Apply dark stylesheet
    apply_stylesheet(app)

    # Show main window
    window = MainWindow()
    window.setWindowIcon(app_icon)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
