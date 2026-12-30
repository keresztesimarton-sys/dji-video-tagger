from datetime import datetime
from pathlib import Path
from typing import Tuple

import piexif

from src.srt_parser import GpsPoint


def decimal_to_dms(value: float, loc: Tuple[str, str]) -> Tuple[Tuple[Tuple[int, int], ...], str]:
    """Tizedes fokot EXIF DMS (fok, perc, másodperc) formátumra alakít."""
    loc_value = loc[1] if value < 0 else loc[0]
    abs_value = abs(value)
    deg = int(abs_value)
    minutes = int((abs_value - deg) * 60)
    seconds = round((abs_value - deg - minutes / 60) * 3600 * 100)
    return ((deg, 1), (minutes, 1), (seconds, 100)), loc_value


def write_gps_exif(image_path: Path, point: GpsPoint) -> None:
    """Beírja a GPS koordinátákat a megadott JPG fájl EXIF metaadataiba."""
    zeroth_ifd = {
        piexif.ImageIFD.Make: "DJI",
        piexif.ImageIFD.Model: "Drone Camera",
        piexif.ImageIFD.Software: "DJI Video Geotagger",
    }
    exif_ifd = {
        piexif.ExifIFD.DateTimeOriginal: datetime.now().strftime("%Y:%m:%d %H:%M:%S")
    }

    lat_dms, lat_ref = decimal_to_dms(point.latitude, ("N", "S"))
    lon_dms, lon_ref = decimal_to_dms(point.longitude, ("E", "W"))
    alt_ref = 0 if point.altitude >= 0 else 1
    alt_tuple = (int(abs(point.altitude) * 100), 100)

    gps_ifd = {
        piexif.GPSIFD.GPSVersionID: (2, 0, 0, 0),
        piexif.GPSIFD.GPSLatitudeRef: lat_ref,
        piexif.GPSIFD.GPSLatitude: lat_dms,
        piexif.GPSIFD.GPSLongitudeRef: lon_ref,
        piexif.GPSIFD.GPSLongitude: lon_dms,
        piexif.GPSIFD.GPSAltitudeRef: alt_ref,
        piexif.GPSIFD.GPSAltitude: alt_tuple,
    }

    exif_bytes = piexif.dump({"0th": zeroth_ifd, "Exif": exif_ifd, "GPS": gps_ifd})
    piexif.insert(exif_bytes, str(image_path))
