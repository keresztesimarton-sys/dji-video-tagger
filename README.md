# DJI Video Geotagger

A modular Python utility that extracts JPEG frames from DJI drone `.MP4` videos at configurable intervals and embeds synchronized GPS coordinates (latitude, longitude, relative altitude) from the accompanying `.SRT` telemetry file directly into EXIF metadata.

Designed to prepare drone video footage for 2D/3D photogrammetry workflows (e.g., DJI Terra, Agisoft Metashape, Pix4D).

## Key Features
- **Modular Architecture:** Core extraction, SRT parsing, and EXIF writing logic are fully decoupled from the UI.
- **Dual Interface:** Supports both a thread-safe dark-mode Desktop GUI (`CustomTkinter`) and a headless CLI (`argparse`) for batch automation.
- **Safe Error Handling:** Handles missing/uppercase `.SRT` files, invalid video metadata, and EXIF write failures cleanly with structured logging.
- **Automated Testing:** Includes `pytest` unit tests covering coordinate conversion (decimal to DMS), telemetry parsing, and edge cases.

## Project Structure
```text
dji-video-tagger/
├── src/
│   ├── srt_parser.py   # DJI SRT telemetry parser
│   ├── exif_writer.py  # Decimal-to-DMS conversion & EXIF injector
│   ├── extractor.py    # Core OpenCV frame extraction engine
│   ├── cli.py          # Command-line interface for automation
│   └── gui.py          # Thread-safe CustomTkinter desktop app
├── tests/
│   └── test_core.py    # Automated pytest suite
├── pytest.ini
└── requirements.txt
```

## Installation
```bash
git clone [https://github.com/keresztesimarton-sys/dji-video-tagger.git](https://github.com/keresztesimarton-sys/dji-video-tagger.git)
cd dji-video-tagger
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Usage

**Desktop GUI:**
```bash
python -m src.gui
```

**Command Line (CLI):**
```bash
python -m src.cli path/to/DJI_0001.MP4 --step-ms 1000 --output-dir ./output_frames
```

**Run Tests:**
```bash
pytest -v
```
