"""
OLX Pro Scraper — Parallel Multi-Browser Scraper untuk Mobil Bekas OLX.
"""

__version__ = "3.0.0"
__app_name__ = "OLX Pro Scraper"


def main():
    """Entry point untuk menjalankan GUI application."""
    import sys
    from PySide6.QtWidgets import QApplication

    from olx_scraper.gui.styles import SPLIT_STYLE
    from olx_scraper.gui.main_window import MainWindow

    app = QApplication(sys.argv)
    app.setStyleSheet(SPLIT_STYLE)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
