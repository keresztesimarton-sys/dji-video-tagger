import logging
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger(__name__)

GPS_PATTERN = re.compile(
    r"latitude.*?([\d.-]+).*?longitude.*?([\d.-]+).*?rel_alt.*?([\d.-]+)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class GpsPoint:
    latitude: float
    longitude: float
    altitude: float


def find_srt_file(video_path: Path) -> Optional[Path]:
    """Megkeresi a videó melletti .srt vagy .SRT fájlt."""
    for ext in (".srt", ".SRT"):
        candidate = video_path.with_suffix(ext)
        if candidate.exists():
            return candidate
    return None


def parse_srt(srt_path: Path) -> List[GpsPoint]:
    """Kinyeri a GPS koordinátákat a DJI SRT fájlból."""
    content = srt_path.read_text(encoding="utf-8", errors="ignore")
    raw_matches = GPS_PATTERN.findall(content)

    points: List[GpsPoint] = []
    for lat_str, lon_str, alt_str in raw_matches:
        try:
            points.append(
                GpsPoint(
                    latitude=float(lat_str),
                    longitude=float(lon_str),
                    altitude=float(alt_str),
                )
            )
        except ValueError:
            logger.warning("Hibás koordináta sor kihagyva: %s, %s, %s", lat_str, lon_str, alt_str)

    return points
