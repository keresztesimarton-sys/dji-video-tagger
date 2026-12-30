import logging
from pathlib import Path
from typing import Callable, Optional

import cv2

from src.exif_writer import write_gps_exif
from src.srt_parser import find_srt_file, parse_srt

logger = logging.getLogger(__name__)

ProgressCallback = Callable[[int, int], None]


def extract_geotagged_frames(
    video_path: Path,
    step_ms: int = 1000,
    output_dir: Optional[Path] = None,
    progress_callback: Optional[ProgressCallback] = None,
) -> tuple[int, Path]:
    """Képkockákat ment ki egy DJI videóból és beírja a GPS EXIF adatokat."""
    if not video_path.exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")
    if step_ms <= 0:
        raise ValueError("step_ms must be greater than 0.")

    srt_path = find_srt_file(video_path)
    if srt_path is None:
        raise FileNotFoundError(f"Matching .srt/.SRT file not found next to {video_path.name}")

    gps_points = parse_srt(srt_path)
    if not gps_points:
        raise ValueError(f"No valid GPS coordinates found in {srt_path.name}")

    target_dir = output_dir or (video_path.parent / f"geotagged_{video_path.stem}")
    target_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Failed to open video file: {video_path}")

    saved_count = 0
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if fps <= 0 or total_frames <= 0:
            raise ValueError("Invalid video metadata (FPS or frame count is 0).")

        duration_ms = (total_frames / fps) * 1000.0
        total_steps = max(1, int(duration_ms / step_ms))

        for i in range(total_steps):
            current_time_ms = i * step_ms
            cap.set(cv2.CAP_PROP_POS_MSEC, current_time_ms)
            ret, frame = cap.read()
            if not ret:
                break

            match_idx = min(
                int((current_time_ms / duration_ms) * len(gps_points)),
                len(gps_points) - 1,
            )
            point = gps_points[match_idx]

            image_path = target_dir / f"frame_{saved_count:04d}.jpg"
            if not cv2.imwrite(str(image_path), frame):
                logger.warning("Failed to write image: %s", image_path)
                continue

            try:
                write_gps_exif(image_path, point)
                saved_count += 1
            except Exception as exc:
                logger.error("EXIF write failed for %s: %s", image_path.name, exc)

            if progress_callback:
                progress_callback(i + 1, total_steps)
    finally:
        cap.release()

    return saved_count, target_dir
