"""Locations of data, model checkpoints and results inside the research folder."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DATA = ROOT / "data"
RAW = DATA / "raw"
PROCESSED = DATA / "processed"
RUNS = ROOT / "runs"
RESULTS = ROOT / "results"
EXPORTS = ROOT / "exports"


def ensure(path: Path) -> Path:
    """Create the directory if it is missing and return it."""
    path.mkdir(parents=True, exist_ok=True)
    return path
