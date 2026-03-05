"""
Data models untuk OLX Mobil Scraper.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class ScrapeConfig:
    """Konfigurasi scraping session."""
    location_slugs: list[str]
    target: int
    headless: bool
    output_dir: str
    existing_csv: Optional[str] = None


@dataclass
class Car:
    """Data model untuk satu listing mobil."""
    url: str = ""
    title: str = ""
    price: str = ""
    location: str = ""
    brand: str = ""
    model: str = ""
    variant: str = ""
    year: str = ""
    mileage: str = ""
    transmission: str = ""
    fuel_type: str = ""
    engine_capacity: str = ""
    description: str = ""
    scraped: str = "N"
    is_car: bool = True

    def to_row(self) -> list[str]:
        """Convert ke list untuk CSV writer."""
        return [
            self.url, self.title, self.price, self.location,
            self.brand, self.model, self.variant, self.year,
            self.mileage, self.transmission, self.fuel_type,
            self.engine_capacity, self.description,
        ]
