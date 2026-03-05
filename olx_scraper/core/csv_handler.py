"""
CSVHandler — Isolasi logic CSV load/save.
"""

from __future__ import annotations

import csv
import os
import re
import threading
import time

from olx_scraper.constants import CSV_HEADERS
from olx_scraper.models import Car


class CSVHandler:
    """
    Handle semua CSV I/O operations.

    Thread-safe: menggunakan external lock dari caller.
    """

    def __init__(self, config_output_dir: str, location_slugs: list[str]):
        self._output_dir = config_output_dir
        self._location_slugs = location_slugs

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def load(self, csv_path: str) -> tuple[list[Car], set[str]]:
        """
        Load existing CSV dan return (records, seen_urls).

        Args:
            csv_path: Path ke file CSV yang akan di-load.

        Returns:
            Tuple of (list[Car], set[str]) — records dan seen URLs.
        """
        records: list[Car] = []
        seen_urls: set[str] = set()

        if not csv_path or not os.path.exists(csv_path):
            return records, seen_urls

        try:
            with open(csv_path, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)

                # Normalize headers (strip spaces)
                reader.fieldnames = (
                    [h.strip() for h in reader.fieldnames]
                    if reader.fieldnames
                    else []
                )

                for row in reader:
                    url = row.get("URL", "").strip()
                    if url:
                        car = Car(
                            url=url,
                            title=row.get("Judul Iklan", ""),
                            price=row.get("Harga", ""),
                            location=row.get("Lokasi", ""),
                            brand=row.get("Merk Mobil", ""),
                            model=row.get("Model Mobil", ""),
                            variant=row.get("Varian", ""),
                            year=row.get("Tahun", ""),
                            mileage=row.get("Kilometer", ""),
                            transmission=row.get("Transmisi", ""),
                            fuel_type=row.get("Bahan Bakar", ""),
                            engine_capacity=row.get(
                                "Kapasitas Mesin (cc)", ""
                            ),
                            description=row.get("Deskripsi", ""),
                            scraped="Y",
                        )
                        records.append(car)
                        seen_urls.add(url)
        except Exception:
            raise

        return records, seen_urls

    def save(self, records: list[Car], lock: threading.Lock):
        """
        Save records ke CSV (thread-safe, deduplicated).

        Args:
            records: List of Car objects to save.
            lock: Threading lock untuk thread safety.
        """
        with lock:
            path = self.get_output_path()

            # Deduplicate
            unique: dict[str, Car] = {}
            for r in records:
                if r.scraped == "Y" and r.url not in unique:
                    unique[r.url] = r

            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(CSV_HEADERS)
                for car in unique.values():
                    writer.writerow(car.to_row())

    def get_output_path(self) -> str:
        """Generate output file path berdasarkan tanggal dan lokasi."""
        date_str = time.strftime("%Y-%m-%d")
        locs = self._location_slugs

        if not locs:
            loc_part = "all"
        elif len(locs) == 1:
            loc_part = locs[0].split("_")[0]
        elif len(locs) <= 3:
            loc_part = "-".join([l.split("_")[0] for l in locs])
        else:
            loc_part = f"multi_{len(locs)}"

        # Clean safe filename
        loc_part = re.sub(r'[\\/*?:"<>|]', "", loc_part)

        return os.path.join(self._output_dir, f"olx_{loc_part}_{date_str}.csv")
