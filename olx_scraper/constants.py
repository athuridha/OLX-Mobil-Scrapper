"""
Constants — Semua konfigurasi dan magic values di satu tempat.
"""

# ----- Scraping Target -----
BASE_URL = "https://www.olx.co.id"
CATEGORY = "mobil-bekas_c198"
DEFAULT_SORTING = "desc-relevance"

# ----- Browser -----
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
WINDOW_CASCADE_OFFSET = 40
WINDOW_CASCADE_SLOTS = 5

# ----- Timing (seconds) -----
PAGE_LOAD_WAIT = 3
LOAD_MORE_WAIT = 2
LOAD_MORE_WAIT_LONG = 3
DETAIL_PAGE_TIMEOUT = 5
OVERVIEW_WAIT = 2
DRIVER_INIT_DELAY = 1
NEW_TAB_TIMEOUT = 5

# ----- Autosave -----
AUTOSAVE_EVERY = 10  # save setiap N items

# ----- Filter -----
FILTER_KEYWORDS = [
    "aksesoris", "sparepart", "velg", "knalpot",
    "ban", "dop", "stir",
]

# ----- CSV -----
CSV_HEADERS = [
    "URL", "Judul Iklan", "Harga", "Lokasi",
    "Merk Mobil", "Model Mobil", "Varian", "Tahun", "Kilometer",
    "Transmisi", "Bahan Bakar", "Kapasitas Mesin (cc)", "Deskripsi",
]

# ----- Selectors -----
class Selectors:
    """CSS selectors untuk OLX pages."""

    # Listing page
    LISTING_LINK = "a[href*='iid-']"
    LOAD_MORE_BTN = "button[data-aut-id='btnLoadMore']"

    # Detail page
    ITEM_TITLE = "[data-aut-id='itemTitle']"
    ITEM_PRICE = "[data-aut-id='itemPrice']"
    ITEM_PRICE_FALLBACK = "span._2xKfz"
    ITEM_VARIANT = ".BxCeR"
    ITEM_FUEL = "[data-aut-id='itemAttribute_fuel']"
    ITEM_MILEAGE = "[data-aut-id='itemAttribute_mileage']"
    ITEM_TRANSMISSION = "[data-aut-id='itemAttribute_transmission']"
    ITEM_DESCRIPTION = "[data-aut-id='itemDescriptionContent']"
    ITEM_DESCRIPTION_META = "meta[property='og:description']"
    ITEM_LOCATION = "[data-aut-id='itemLocation']"
    ITEM_LOCATION_SPAN = "span[data-aut-id='itemLocation']"
    ITEM_INFO_SPAN = "[data-aut-id='itemInfo'] span"

    # Overview section
    OVERVIEW_DETAILS = "[data-aut-id='overviewDetails']"
    OVERVIEW_ITEM_A = "[data-aut-id='overviewDetails'] .aznCj"
    OVERVIEW_ITEM_B = "[data-aut-id='overviewDetails'] ._3dS7E"
    OVERVIEW_LABEL = "._CCSn"
    OVERVIEW_VALUE = "._3VRXh"

    # Breadcrumb
    BREADCRUMB_LINK = 'a[href*="_g"]'
