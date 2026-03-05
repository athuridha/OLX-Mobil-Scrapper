"""
SingleLocationScraper — Dedicated thread untuk scrape satu lokasi OLX.

Menggunakan:
- browser.create_driver() untuk browser setup
- DataExtractor untuk data extraction
"""

from __future__ import annotations

import threading
import time
import traceback

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from olx_scraper.constants import (
    Selectors,
    BASE_URL,
    CATEGORY,
    DEFAULT_SORTING,
    PAGE_LOAD_WAIT,
    LOAD_MORE_WAIT,
    LOAD_MORE_WAIT_LONG,
    NEW_TAB_TIMEOUT,
)
from olx_scraper.models import ScrapeConfig
from olx_scraper.core.browser import create_driver
from olx_scraper.core.extractors import DataExtractor


class SingleLocationScraper(threading.Thread):
    """
    Dedicated thread for one browser instance scraping one location.
    """

    def __init__(
        self,
        location: str,
        config: ScrapeConfig,
        shared_records: list,
        seen_urls: set,
        stop_event: threading.Event,
        lock: threading.Lock,
        log_method,
        progress_method,
    ):
        super().__init__()
        self.location = location
        self.config = config
        self.shared_records = shared_records
        self.seen_urls = seen_urls
        self.stop_event = stop_event
        self.lock = lock
        self.log = log_method
        self.report_progress = progress_method

        self.driver = None
        self.extractor = None
        self.daemon = True

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def run(self):
        try:
            self.driver = create_driver(
                headless=self.config.headless,
                location=self.location,
            )
            self.extractor = DataExtractor(self.driver)
            self._scrape_listing_page()
        except Exception as e:
            self.log(f"[Err-{self.location}] {str(e)}")
            traceback.print_exc()
        finally:
            if self.driver:
                try:
                    self.driver.quit()
                except Exception:
                    pass

    # ------------------------------------------------------------------
    # Listing page loop
    # ------------------------------------------------------------------

    def _scrape_listing_page(self):
        loc = self.location
        prefix = f"[{loc}]" if loc else "[Global]"

        base = (
            f"{BASE_URL}/{loc}/{CATEGORY}"
            if loc
            else f"{BASE_URL}/{CATEGORY}"
        )
        url = f"{base}?sorting={DEFAULT_SORTING}"

        self.log(f"{prefix} Visiting: {url}")
        self.driver.get(url)
        time.sleep(PAGE_LOAD_WAIT)

        while not self.stop_event.is_set():
            # Check target reached
            with self.lock:
                valid_total = sum(
                    1 for r in self.shared_records if r.scraped == "Y"
                )
            if valid_total >= self.config.target:
                break

            try:
                candidates = self._collect_candidates(prefix)

                if candidates is None:
                    break  # End of list

                if not candidates:
                    continue  # Load more clicked, retry

                self._scrape_candidates(candidates, prefix)
                self._try_load_more(prefix)

            except Exception as e:
                self.log(f"{prefix} Listing error: {e}")
                break

    def _collect_candidates(self, prefix: str) -> list[str] | None:
        """
        Collect unique candidate URLs dari listing page.

        Returns:
            list[str] — URLs to scrape.
            None — end of list reached.
            [] (empty) — load more was clicked, caller should continue loop.
        """
        links = self.driver.find_elements(
            By.CSS_SELECTOR, Selectors.LISTING_LINK
        )
        candidates: list[str] = []

        with self.lock:
            for a in links:
                href = a.get_attribute("href")
                is_exist = any(
                    r.url == href for r in self.shared_records
                )
                if href and href not in self.seen_urls and not is_exist:
                    candidates.append(href)
                    self.seen_urls.add(href)

        if not candidates:
            try:
                btn = self.driver.find_element(
                    By.CSS_SELECTOR, Selectors.LOAD_MORE_BTN
                )
                btn.click()
                time.sleep(LOAD_MORE_WAIT)
                return []  # Signal to continue loop
            except Exception:
                self.log(f"{prefix} End of list for this page.")
                return None  # Signal to break

        return candidates

    def _scrape_candidates(self, candidates: list[str], prefix: str):
        """Scrape detail pages dari candidate URLs (new tab strategy)."""
        for href in candidates:
            if self.stop_event.is_set():
                break

            with self.lock:
                if (
                    sum(1 for r in self.shared_records if r.scraped == "Y")
                    >= self.config.target
                ):
                    break

            try:
                main_window = self.driver.current_window_handle
                self.driver.execute_script(
                    "window.open(arguments[0]);", href
                )

                WebDriverWait(self.driver, NEW_TAB_TIMEOUT).until(
                    lambda d: len(d.window_handles) > 1
                )
                self.driver.switch_to.window(
                    self.driver.window_handles[-1]
                )

                car = self.extractor.extract_car(href)

                self.driver.close()
                self.driver.switch_to.window(main_window)

                if car:
                    with self.lock:
                        if not any(
                            r.url == car.url for r in self.shared_records
                        ):
                            self.shared_records.append(car)
                        count = sum(
                            1 for r in self.shared_records
                            if r.scraped == "Y"
                        )

                    self.log(
                        f"{prefix} [OK] {car.brand} {car.model}"
                        f" | {car.location}"
                    )
                    self.report_progress(count, self.config.target)

            except Exception:
                try:
                    if len(self.driver.window_handles) > 1:
                        self.driver.close()
                    self.driver.switch_to.window(main_window)
                except Exception:
                    pass

    def _try_load_more(self, prefix: str):
        """Click load more button, break loop jika tidak ada."""
        try:
            btn = self.driver.find_element(
                By.CSS_SELECTOR, Selectors.LOAD_MORE_BTN
            )
            btn.click()
            time.sleep(LOAD_MORE_WAIT_LONG)
        except Exception:
            raise StopIteration("No more pages")
