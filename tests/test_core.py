from pathlib import Path

import pytest

from src.exif_writer import decimal_to_dms
from src.extractor import extract_geotagged_frames
from src.srt_parser import GpsPoint, find_srt_file, parse_srt


def test_decimal_to_dms_positive_latitude():
    dms, ref = decimal_to_dms(48.165, ("N", "S"))
    assert ref == "N"
    assert dms[0] == (48, 1)
    assert dms[1] == (9, 1)
    assert dms[2] == (5400, 100)


def test_decimal_to_dms_negative_longitude():
    dms, ref = decimal_to_dms(-122.5, ("E", "W"))
    assert ref == "W"
    assert dms[0] == (122, 1)
    assert dms[1] == (30, 1)
    assert dms[2] == (0, 100)


def test_parse_srt_extracts_valid_points(tmp_path: Path):
    srt_file = tmp_path / "DJI_0001.SRT"
    srt_file.write_text(
        "1\n00:00:00,000 --> 00:00:01,000\n"
        "[latitude: 48.1650] [longitude: 21.2010] [rel_alt: 35.500]\n"
        "2\n00:00:01,000 --> 00:00:02,000\n"
        "[latitude: 48.1655] [longitude: 21.2015] [rel_alt: -2.000]\n",
        encoding="utf-8",
    )

    points = parse_srt(srt_file)
    assert len(points) == 2
    assert points[0] == GpsPoint(latitude=48.165, longitude=21.201, altitude=35.5)
    assert points[1] == GpsPoint(latitude=48.1655, longitude=21.2015, altitude=-2.0)


def test_find_srt_file_handles_uppercase_extension(tmp_path: Path):
    video = tmp_path / "flight.mp4"
    video.write_bytes(b"")
    srt = tmp_path / "flight.SRT"
    srt.write_text("dummy", encoding="utf-8")

    found = find_srt_file(video)
    assert found == srt


def test_extractor_raises_on_missing_video(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        extract_geotagged_frames(tmp_path / "missing.mp4")


def test_extractor_raises_on_invalid_step(tmp_path: Path):
    video = tmp_path / "flight.mp4"
    video.write_bytes(b"")
    with pytest.raises(ValueError):
        extract_geotagged_frames(video, step_ms=0)
