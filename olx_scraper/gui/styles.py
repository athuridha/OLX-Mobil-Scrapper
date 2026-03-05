"""
Stylesheet (QSS) untuk OLX Pro Scraper GUI.
"""

SPLIT_STYLE = """
/* Global */
QMainWindow, QWidget {
    font-family: "Segoe UI", sans-serif;
}

/* SIDEBAR (LEFT) */
QFrame#Sidebar {
    background-color: #ffffff;
    border-right: 1px solid #e5e7eb;
}
QLabel#Brand {
    font-size: 20px;
    font-weight: 800;
    color: #4f46e5;
    margin-bottom: 20px;
}
QLabel#BrandSub {
    font-size: 12px;
    color: #6b7280;
    margin-bottom: 30px;
}
QLabel#FormLabel {
    font-size: 13px;
    font-weight: 600;
    color: #374151;
    margin-top: 10px;
}

/* Inputs in Sidebar */
QLineEdit, QTextEdit, QSpinBox {
    background-color: #f9fafb;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 8px;
    font-size: 13px;
    color: #1f2937;
}
QLineEdit:focus, QTextEdit:focus, QSpinBox:focus {
    background-color: #ffffff;
    border: 1px solid #4f46e5;
}

/* MAIN CONTENT (RIGHT) */
QFrame#Content {
    background-color: #f3f4f6;
}
QFrame#Card {
    background-color: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
}

/* Buttons */
QPushButton#PrimaryBtn {
    background-color: #4f46e5;
    color: white;
    border: none;
    border-radius: 6px;
    font-weight: 600;
    font-size: 14px;
    padding: 12px;
    text-align: center;
}
QPushButton#PrimaryBtn:hover { background-color: #4338ca; }
QPushButton#PrimaryBtn:pressed { background-color: #3730a3; }
QPushButton#PrimaryBtn:disabled { background-color: #d1d5db; color: #9ca3af; }

QPushButton#StopBtn {
    background-color: #ffffff;
    color: #ef4444;
    border: 1px solid #ef4444;
    border-radius: 6px;
    font-weight: 600;
    font-size: 14px;
    padding: 12px;
}
QPushButton#StopBtn:hover { background-color: #fef2f2; }
QPushButton#StopBtn:pressed { background-color: #fee2e2; }
QPushButton#StopBtn:disabled { border-color: #e5e7eb; color: #d1d5db; }

QPushButton#SaveBtn {
    background-color: #ffffff;
    color: #059669;
    border: 1px solid #059669;
    border-radius: 6px;
    font-weight: 600;
    font-size: 14px;
    padding: 12px;
}
QPushButton#SaveBtn:hover { background-color: #ecfdf5; }
QPushButton#SaveBtn:pressed { background-color: #d1fae5; }
QPushButton#SaveBtn:disabled { border-color: #e5e7eb; color: #d1d5db; }

QPushButton#BrowseBtn {
    background-color: #f3f4f6;
    border: 1px solid #d1d5db;
    color: #374151;
    border-radius: 6px;
}
QPushButton#BrowseBtn:hover { background-color: #e5e7eb; }

/* Progress & Log */
QLabel#StatusTitle {
    font-size: 18px;
    font-weight: 700;
    color: #111827;
}
QLabel#StatusSub {
    font-size: 13px;
    color: #6b7280;
}
QProgressBar {
    background-color: #e5e7eb;
    border-radius: 4px;
    height: 10px;
    text-align: center;
}
QProgressBar::chunk {
    background-color: #4f46e5;
    border-radius: 4px;
}
QPlainTextEdit#LogView {
    background-color: #111827;
    color: #e5e7eb;
    border-radius: 8px;
    border: none;
    font-family: "Consolas", "Monaco", monospace;
    font-size: 12px;
    padding: 10px;
}

/* ScrollBar */
QScrollBar:vertical {
    background-color: transparent;
    width: 8px;
    margin: 0px;
}
QScrollBar::handle:vertical {
    background-color: #d1d5db;
    min-height: 20px;
    border-radius: 4px;
    color: #9ca3af;
}
QScrollBar::handle:vertical:hover { background-color: #9ca3af; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
"""
