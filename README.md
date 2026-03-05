# 🚗 OLX Pro Scraper

> Parallel multi-browser scraper untuk mobil bekas OLX Indonesia

## ✨ Fitur

- **Parallel Browsers** — Buka multiple browser sekaligus untuk scrape multi-lokasi
- **Deep Scrape** — New Tab Strategy untuk detail page yang lebih cepat
- **Autosave** — Data otomatis tersimpan setiap 10 items
- **Resume** — Lanjutkan scraping dari CSV yang sudah ada
- **Modern GUI** — PySide6 dengan split layout yang rapi
- **Robust Extraction** — JSON + Breadcrumb + DOM fallback

## 📂 Project Structure

```
olx pro/
├── run.py                     ← Entry point
├── pyproject.toml             ← Project config
├── requirements.txt           ← Dependencies
├── assets/
│   └── icon.png
└── olx_scraper/               ← Main package
    ├── __init__.py
    ├── constants.py            ← All config & selectors
    ├── models.py               ← Car, ScrapeConfig
    ├── utils.py                ← Text helpers
    ├── core/                   ← Business logic
    │   ├── browser.py          ← Chrome driver setup
    │   ├── extractors.py       ← Data extraction methods
    │   ├── csv_handler.py      ← CSV load/save
    │   ├── scraper.py          ← Location scraper thread
    │   └── worker.py           ← QThread orchestrator
    └── gui/                    ← User interface
        ├── styles.py           ← QSS stylesheet
        └── main_window.py      ← Main window
```

## 🚀 Quick Start

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run

```bash
python run.py
```

### Atau install sebagai package

```bash
pip install -e .
olx-scraper
```

## 📋 Output

CSV dengan kolom:

| Kolom | Deskripsi |
|-------|-----------|
| URL | Link iklan |
| Judul Iklan | Judul listing |
| Harga | Harga mobil |
| Lokasi | Kota/Kabupaten |
| Merk Mobil | Toyota, Honda, dll |
| Model Mobil | Avanza, Jazz, dll |
| Varian | Tipe spesifik |
| Tahun | Tahun produksi |
| Kilometer | Jarak tempuh |
| Transmisi | Manual/Automatic |
| Bahan Bakar | Bensin/Diesel |
| Kapasitas Mesin (cc) | Kapasitas mesin |
| Deskripsi | Deskripsi iklan |

## ⚙️ Konfigurasi

Semua setting ada di `olx_scraper/constants.py`:

- **BASE_URL** — Target website
- **USER_AGENT** — Browser user agent
- **AUTOSAVE_EVERY** — Interval autosave (default: 10 items)
- **FILTER_KEYWORDS** — Keyword filter non-mobil
- **Selectors** — CSS selectors untuk OLX pages

## 📝 License

MIT
