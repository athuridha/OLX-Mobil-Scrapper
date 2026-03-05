"""
ScraperWorker — QThread orchestrator yang mengelola multiple
SingleLocationScraper threads.
"""

from __future__ import annotations

import threading
import traceback
from typing import List

from PySide6.QtCore import QThread, Signal

from olx_scraper.constants import AUTOSAVE_EVERY
from olx_scraper.models import Car, ScrapeConfig
from olx_scraper.core.scraper import SingleLocationScraper
from olx_scraper.core.csv_handler import CSVHandler


class ScraperWorker(QThread):
    """
    Orchestrator for multiple SingleLocationScraper threads.
    """

    log_signal = Signal(str)
    progress_signal = Signal(int, int)
    finished_signal = Signal(str)
    error_signal = Signal(str)

    def __init__(self, config: ScrapeConfig):
        super().__init__()
        self.config = config
        self.records: list[Car] = []
        self.seen_urls: set[str] = set()

        self.stop_event = threading.Event()
        self.file_lock = threading.Lock()
        self.threads: List[SingleLocationScraper] = []

        self.csv_handler = CSVHandler(
            config_output_dir=config.output_dir,
            location_slugs=config.location_slugs,
        )

    def request_stop(self):
        self.stop_event.set()

    def _log(self, msg: str):
        self.log_signal.emit(msg)

    def _progress(self, curr: int, total: int):
        self.progress_signal.emit(curr, total)
        # Periodic autosave
        if curr > 0 and curr % AUTOSAVE_EVERY == 0:
            self.csv_handler.save(self.records, self.file_lock)

    def run(self):
        try:
            if self.config.existing_csv:
                self._load_existing()

            locs = self.config.location_slugs or [""]
            self._log(
                f"Starting parallel scraping for {len(locs)} location(s)..."
            )

            # Spawn threads
            for loc in locs:
                if self.stop_event.is_set():
                    break
                t = SingleLocationScraper(
                    location=loc,
                    config=self.config,
                    shared_records=self.records,
                    seen_urls=self.seen_urls,
                    stop_event=self.stop_event,
                    lock=self.file_lock,
                    log_method=self._log,
                    progress_method=self._progress,
                )
                self.threads.append(t)
                t.start()

            # Wait for all threads
            for t in self.threads:
                t.join()

            self.csv_handler.save(self.records, self.file_lock)
            self.finished_signal.emit(self.csv_handler.get_output_path())

        except Exception as e:
            self.error_signal.emit(str(e))
            traceback.print_exc()

    def _load_existing(self):
        """Load existing CSV records."""
        try:
            records, seen = self.csv_handler.load(self.config.existing_csv)
            self.records.extend(records)
            self.seen_urls.update(seen)
            self._log(
                f"Loaded {len(records)} existing records full data."
            )
        except Exception as e:
            self._log(f"Error loading CSV: {e}")

    def force_save(self):
        """Public method to trigger save from GUI thread safely."""
        self.csv_handler.save(self.records, self.file_lock)
        self._log("Manual save executed successfully.")
