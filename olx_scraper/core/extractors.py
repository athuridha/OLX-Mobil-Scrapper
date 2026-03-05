"""
DataExtractor — Kelas untuk extract data dari halaman detail OLX.

Semua logic extraction (lokasi, engine capacity, overview values, dll)
dikumpulkan di sini agar scraper.py tetap bersih.
"""

from __future__ import annotations

import re
from typing import Optional

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from olx_scraper.constants import (
    Selectors,
    OVERVIEW_WAIT,
    DETAIL_PAGE_TIMEOUT,
    FILTER_KEYWORDS,
)
from olx_scraper.models import Car
from olx_scraper.utils import (
    clean_text,
    extract_year_from_title,
    extract_brand_model_from_title,
)


class DataExtractor:
    """
    Extract car data dari halaman detail OLX.

    Menerima WebDriver instance dan menyediakan methods untuk
    mengambil berbagai data points dari halaman aktif.
    """

    def __init__(self, driver: WebDriver):
        self.driver = driver

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def extract_car(self, url: str) -> Optional[Car]:
        """
        Extract data mobil lengkap dari halaman detail yang sedang aktif.

        Returns:
            Car object jika valid, None jika bukan mobil atau error.
        """
        try:
            self._wait_for_page()

            car = Car(url=url)

            # 1. Main Info
            car.title = (
                self._get_text(Selectors.ITEM_TITLE)
                or self._get_text("h1")
            )
            car.price = (
                self._get_text(Selectors.ITEM_PRICE)
                or self._get_text(Selectors.ITEM_PRICE_FALLBACK)
            )

            # 2. Attributes
            car.variant = self._get_text(Selectors.ITEM_VARIANT)
            car.fuel_type = self._get_text(Selectors.ITEM_FUEL)
            car.mileage = self._get_text(Selectors.ITEM_MILEAGE)
            car.transmission = self._get_text(Selectors.ITEM_TRANSMISSION)

            # 3. Location & Engine
            car.location = (
                self._get_location_from_breadcrumb()
                or self._get_overview_value("lokasi")
                or self._get_location_fallback()
            )

            car.engine_capacity = (
                self._get_engine_capacity_from_json()
                or self._get_overview_value("kapasitas mesin")
            )

            # 4. Description
            car.description = (
                self._get_text(Selectors.ITEM_DESCRIPTION)
                or self._get_attr(Selectors.ITEM_DESCRIPTION_META, "content")
            )

            # 5. Metadata from title
            car.year = extract_year_from_title(car.title)
            car.brand, car.model = extract_brand_model_from_title(car.title)

            # 6. JSON fallback
            self._fill_from_json(car)

            car.scraped = "Y"

            # 7. Filter non-car items
            if self._is_filtered(car.title):
                return None

            return car
        except Exception:
            return None

    # ------------------------------------------------------------------
    # Element helpers
    # ------------------------------------------------------------------

    def _wait_for_page(self):
        """Wait until h1 is present."""
        try:
            WebDriverWait(self.driver, DETAIL_PAGE_TIMEOUT).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "h1"))
            )
        except Exception:
            pass

    def _get_text(self, selector: str) -> str:
        """Get visible text dari element."""
        try:
            el = self.driver.find_element(By.CSS_SELECTOR, selector)
            return clean_text(el.text)
        except NoSuchElementException:
            return ""

    def _get_attr(self, selector: str, attr: str) -> str:
        """Get attribute value dari element."""
        try:
            el = self.driver.find_element(By.CSS_SELECTOR, selector)
            return el.get_attribute(attr) or ""
        except NoSuchElementException:
            return ""

    def _get_overview_value(self, label: str) -> str:
        """Get value dari overview details section by label."""
        want = clean_text(label).lower()
        try:
            WebDriverWait(self.driver, OVERVIEW_WAIT).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, Selectors.OVERVIEW_DETAILS)
                )
            )
        except Exception:
            pass

        containers = []
        for sel in (Selectors.OVERVIEW_ITEM_A, Selectors.OVERVIEW_ITEM_B):
            try:
                containers.extend(
                    self.driver.find_elements(By.CSS_SELECTOR, sel)
                )
            except Exception:
                pass

        for item in containers:
            try:
                l_el = item.find_element(By.CSS_SELECTOR, Selectors.OVERVIEW_LABEL)
                v_el = item.find_element(By.CSS_SELECTOR, Selectors.OVERVIEW_VALUE)
                got = clean_text(l_el.text).lower()
                if want in got or got in want:
                    return clean_text(v_el.text)
            except Exception:
                continue
        return ""

    # ------------------------------------------------------------------
    # Specialized extractors
    # ------------------------------------------------------------------

    def _get_engine_capacity_from_json(self) -> str:
        """Extract engine capacity dari page source JSON."""
        try:
            source = self.driver.page_source
            patterns = [
                r'"engine_capacity"\s*:\s*"([^"]+)"',
                r'"key"\s*:\s*"m_engine_capacity"[^}]*"(?:value_name|formatted_value|value)"\s*:\s*"([^"]+)"',
                r'"key"\s*:\s*"m_capacity"[^}]*"(?:value_name|formatted_value|value)"\s*:\s*"([^"]+)"',
                r'"kapasitas"\s*:\s*"([^"]+)"',
            ]
            for pattern in patterns:
                match = re.search(pattern, source)
                if match:
                    val = match.group(1).encode().decode("unicode_escape")
                    return clean_text(val)
        except Exception:
            pass
        return ""

    def _get_location_from_breadcrumb(self) -> str:
        """Extract lokasi dari breadcrumb links."""
        try:
            links = self.driver.find_elements(
                By.CSS_SELECTOR, Selectors.BREADCRUMB_LINK
            )
            parts: list[str] = []
            for link in links:
                href = link.get_attribute("href") or ""
                if re.search(r"_g[2-5]\d{5,}", href):
                    text = clean_text(link.text)
                    if text and text.lower() not in [
                        "beranda", "home", "mobil", "mobil bekas",
                    ]:
                        cleaned = text
                        for prefix in ["Mobil Bekas dalam ", "dalam "]:
                            if cleaned.startswith(prefix):
                                cleaned = cleaned[len(prefix):]
                        if " dalam " in cleaned:
                            cleaned = cleaned.split(" dalam ")[-1]
                        if cleaned and len(cleaned) >= 3 and cleaned not in parts:
                            parts.append(cleaned)
            if parts:
                relevant = parts[-2:] if len(parts) >= 2 else parts
                relevant.reverse()
                return ", ".join(relevant)
        except Exception:
            pass
        return ""

    def _get_location_fallback(self) -> str:
        """Fallback location extraction dari berbagai selectors."""
        selectors = [
            Selectors.ITEM_LOCATION,
            Selectors.ITEM_LOCATION_SPAN,
            "[class*='location']",
            Selectors.ITEM_INFO_SPAN,
        ]
        for sel in selectors:
            txt = self._get_text(sel)
            if txt and len(txt) >= 5:
                return txt
        try:
            og = self._get_attr(Selectors.ITEM_DESCRIPTION_META, "content")
            match = re.search(
                r"[Ll]okasi[:\s]+([A-Za-z\s\-,]+?)(?:\s*Harga|\s*$|Rp)", og
            )
            if match:
                return clean_text(match.group(1))
        except Exception:
            pass
        return ""

    def _fill_from_json(self, car: Car):
        """Fill missing data dari embedded JSON di page source."""
        if car.year and car.brand:
            return
        try:
            src = self.driver.page_source
            if not car.year:
                m_y = re.search(
                    r'"key":\s*"m_year"[^}]*"value":\s*"?(\d+)"?', src
                )
                if m_y:
                    car.year = m_y.group(1)
            if not car.brand:
                m_b = re.search(
                    r'"key":\s*"m_merek"[^}]*"value_name":\s*"([^"]+)"', src
                )
                if m_b:
                    car.brand = m_b.group(1)
            if not car.model:
                m_m = re.search(
                    r'"key":\s*"m_tipe"[^}]*"value_name":\s*"([^"]+)"', src
                )
                if m_m:
                    car.model = m_m.group(1)
        except Exception:
            pass

    @staticmethod
    def _is_filtered(title: str) -> bool:
        """Check apakah judul mengandung keyword non-mobil."""
        title_lower = title.lower()
        return any(kw in title_lower for kw in FILTER_KEYWORDS)
