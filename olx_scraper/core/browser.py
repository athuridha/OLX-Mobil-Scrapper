"""
Browser — Setup dan konfigurasi Chrome WebDriver.
"""

from __future__ import annotations

import time

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

from olx_scraper.constants import (
    USER_AGENT,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    WINDOW_CASCADE_OFFSET,
    WINDOW_CASCADE_SLOTS,
    DRIVER_INIT_DELAY,
)


def create_driver(
    headless: bool = False,
    location: str = "",
) -> webdriver.Chrome:
    """
    Buat dan return Chrome WebDriver instance.

    Args:
        headless: Jalankan browser tanpa UI.
        location: Location slug untuk cascade positioning.

    Returns:
        Configured Chrome WebDriver.
    """
    opts = Options()
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-notifications")
    opts.add_argument("--disable-blink-features=AutomationControlled")

    if headless:
        opts.add_argument("--headless=new")

    opts.add_argument(f"--user-agent={USER_AGENT}")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=opts,
    )

    # Position windows to visually distinguish them (cascade)
    try:
        time.sleep(DRIVER_INIT_DELAY)
        offset = (abs(hash(location)) % WINDOW_CASCADE_SLOTS) * WINDOW_CASCADE_OFFSET
        driver.set_window_position(50 + offset, 50 + offset)
        driver.set_window_size(WINDOW_WIDTH, WINDOW_HEIGHT)
    except Exception:
        pass

    return driver
