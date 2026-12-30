import argparse
import logging
import sys
from pathlib import Path

from src.extractor import extract_geotagged_frames


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract geotagged JPG frames from a DJI MP4 video using its matching SRT file."
    )
    parser.add_argument("video", type=Path, help="Path to the input .MP4 video file.")
    parser.add_argument(
        "--step-ms",
        type=int,
        default=1000,
        help="Frame extraction interval in milliseconds (default: 1000).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Optional output directory for extracted frames.",
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    def on_progress(current: int, total: int) -> None:
        print(f"\rProcessing: {current}/{total}", end="", flush=True)

    try:
        saved, out_dir = extract_geotagged_frames(
            video_path=args.video,
            step_ms=args.step_ms,
            output_dir=args.output_dir,
            progress_callback=on_progress,
        )
        print(f"\nDone. Saved {saved} geotagged frames to: {out_dir}")
        return 0
    except Exception as exc:
        print(f"\nError: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
