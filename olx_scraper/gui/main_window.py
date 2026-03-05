"""
MainWindow — GUI utama OLX Pro Scraper.
"""

from __future__ import annotations

import os

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QCheckBox,
    QLineEdit,
    QTextEdit,
    QFileDialog,
    QMessageBox,
    QProgressBar,
    QPlainTextEdit,
    QFrame,
)
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt

from olx_scraper import __app_name__
from olx_scraper.models import ScrapeConfig
from olx_scraper.utils import parse_location_slugs
from olx_scraper.core.worker import ScraperWorker


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{__app_name__} (Parallel)")

        # Set App Icon
        project_root = os.path.dirname(
            os.path.dirname(os.path.dirname(__file__))
        )
        icon_path = os.path.join(project_root, "assets", "icon.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.resize(1000, 650)
        self.worker = None

        self._init_ui()

    # ------------------------------------------------------------------
    # UI Construction
    # ------------------------------------------------------------------

    def _init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)

        layout = QHBoxLayout(main_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._build_sidebar(layout)
        self._build_content(layout)

    def _build_sidebar(self, parent_layout: QHBoxLayout):
        """Build left sidebar with form controls."""
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(280)
        parent_layout.addWidget(sidebar)

        lay = QVBoxLayout(sidebar)
        lay.setContentsMargins(25, 30, 25, 30)
        lay.setSpacing(15)

        # Brand
        brand = QLabel("OLX SCRAPER")
        brand.setObjectName("Brand")
        lay.addWidget(brand)

        brand_sub = QLabel("Parallel Multi-Browser Edition")
        brand_sub.setObjectName("BrandSub")
        lay.addWidget(brand_sub)

        # Form: Location
        self._add_label(lay, "Target Locations")
        self.txt_loc = QTextEdit()
        self.txt_loc.setPlaceholderText(
            "jakarta-dki_g2000007\ndepok-kota_g4000024\n"
            "(One per line = 1 Browser each)"
        )
        self.txt_loc.setMaximumHeight(80)
        lay.addWidget(self.txt_loc)

        # Form: Target
        self._add_label(lay, "Total Target Items")
        self.spin_tgt = QSpinBox()
        self.spin_tgt.setRange(1, 99999)
        self.spin_tgt.setValue(50)
        self.spin_tgt.setFixedHeight(40)
        lay.addWidget(self.spin_tgt)

        # Form: Headless
        self.chk_head = QCheckBox("Headless Mode")
        self.chk_head.setStyleSheet(
            "color: #374151; font-weight: 500; margin-top: 5px;"
        )
        lay.addWidget(self.chk_head)

        # Form: Output
        self._add_label(lay, "Output Folder")
        row_out = QHBoxLayout()
        self.txt_out = QLineEdit(os.getcwd())
        btn_browse = self._make_browse_btn(self._browse)
        row_out.addWidget(self.txt_out)
        row_out.addWidget(btn_browse)
        lay.addLayout(row_out)

        # Form: CSV Resume
        self._add_label(lay, "Resume from CSV (Optional)")
        row_csv = QHBoxLayout()
        self.txt_csv = QLineEdit()
        self.txt_csv.setPlaceholderText("Select existing .csv")
        btn_csv = self._make_browse_btn(self._browse_csv)
        row_csv.addWidget(self.txt_csv)
        row_csv.addWidget(btn_csv)
        lay.addLayout(row_csv)

        lay.addStretch()

        # Action Buttons
        self.btn_start = self._make_action_btn(
            "START SCRAPING", "PrimaryBtn", self._start, lay
        )
        self.btn_stop = self._make_action_btn(
            "STOP ALL PROCESSES", "StopBtn", self._stop, lay, enabled=False
        )
        self.btn_save = self._make_action_btn(
            "FORCE SAVE DATA", "SaveBtn", self._save_manual, lay, enabled=False
        )

    def _build_content(self, parent_layout: QHBoxLayout):
        """Build right content area with status and log."""
        content = QFrame()
        content.setObjectName("Content")
        parent_layout.addWidget(content)

        lay = QVBoxLayout(content)
        lay.setContentsMargins(40, 40, 40, 40)
        lay.setSpacing(20)

        # Status header
        header = QHBoxLayout()
        v_stat = QVBoxLayout()

        self.lbl_stat_title = QLabel("System Ready")
        self.lbl_stat_title.setObjectName("StatusTitle")
        self.lbl_stat_sub = QLabel("Add locations to start scraping")
        self.lbl_stat_sub.setObjectName("StatusSub")
        v_stat.addWidget(self.lbl_stat_title)
        v_stat.addWidget(self.lbl_stat_sub)
        header.addLayout(v_stat)
        header.addStretch()

        self.lbl_progress_text = QLabel("0/0")
        self.lbl_progress_text.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: #4f46e5;"
        )
        header.addWidget(self.lbl_progress_text)
        lay.addLayout(header)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        lay.addWidget(self.progress_bar)

        # Log
        lbl_log = QLabel("Parallel Activity Log")
        lbl_log.setStyleSheet(
            "font-weight: 700; color: #374151; margin-top: 10px;"
        )
        lay.addWidget(lbl_log)

        self.log_view = QPlainTextEdit()
        self.log_view.setObjectName("LogView")
        self.log_view.setReadOnly(True)
        lay.addWidget(self.log_view)

    # ------------------------------------------------------------------
    # UI Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _add_label(layout: QVBoxLayout, text: str):
        lbl = QLabel(text)
        lbl.setObjectName("FormLabel")
        layout.addWidget(lbl)

    @staticmethod
    def _make_browse_btn(callback) -> QPushButton:
        btn = QPushButton("...")
        btn.setObjectName("BrowseBtn")
        btn.setFixedSize(30, 36)
        btn.clicked.connect(callback)
        return btn

    @staticmethod
    def _make_action_btn(
        text: str,
        name: str,
        callback,
        layout: QVBoxLayout,
        enabled: bool = True,
    ) -> QPushButton:
        btn = QPushButton(text)
        btn.setObjectName(name)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setEnabled(enabled)
        btn.clicked.connect(callback)
        layout.addWidget(btn)
        return btn

    # ------------------------------------------------------------------
    # Slots / Callbacks
    # ------------------------------------------------------------------

    def _browse(self):
        d = QFileDialog.getExistingDirectory(self, "Select Folder")
        if d:
            self.txt_out.setText(d)

    def _browse_csv(self):
        f, _ = QFileDialog.getOpenFileName(
            self, "Select CSV", "", "CSV Files (*.csv)"
        )
        if f:
            self.txt_csv.setText(f)

    def _start(self):
        cfg = ScrapeConfig(
            location_slugs=parse_location_slugs(self.txt_loc.toPlainText()),
            target=self.spin_tgt.value(),
            headless=self.chk_head.isChecked(),
            output_dir=self.txt_out.text(),
            existing_csv=self.txt_csv.text(),
        )

        if not cfg.location_slugs:
            QMessageBox.warning(
                self, "No Location",
                "Please enter at least one location slug.",
            )
            return

        self.worker = ScraperWorker(cfg)
        self.worker.log_signal.connect(self._log)
        self.worker.progress_signal.connect(self._prog)
        self.worker.finished_signal.connect(self._done)
        self.worker.error_signal.connect(self._err)

        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.btn_save.setEnabled(True)
        self.lbl_stat_title.setText(
            f"Running {len(cfg.location_slugs)} Parallel Browsers"
        )
        self.lbl_stat_sub.setText("Collecting data from multiple sources...")
        self.progress_bar.setValue(0)
        self.progress_bar.setMaximum(cfg.target)
        self.log_view.clear()

        self.worker.start()

    def _stop(self):
        if self.worker:
            self.worker.request_stop()
            self._log("Stopping all browsers... (this may take a moment)")
            self.btn_save.setEnabled(False)

    def _save_manual(self):
        if self.worker:
            self.worker.force_save()

    def _log(self, msg: str):
        self.log_view.appendPlainText(msg)

    def _prog(self, curr: int, total: int):
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(curr)
        self.lbl_progress_text.setText(f"{curr}/{total}")

    def _done(self, path: str):
        self.lbl_stat_title.setText("Scraping Completed")
        self.lbl_stat_sub.setText("Data saved successfully.")
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_save.setEnabled(False)
        QMessageBox.information(self, "Success", f"File saved:\n{path}")

    def _err(self, msg: str):
        self.lbl_stat_title.setText("Error Occurred")
        self.lbl_stat_sub.setText("Process stopped due to error.")
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_save.setEnabled(False)
        QMessageBox.critical(self, "Error", msg)

    def closeEvent(self, event):
        if self.worker:
            self.worker.request_stop()
            if self.worker.isRunning():
                self.worker.terminate()
        event.accept()
