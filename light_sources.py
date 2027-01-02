"""CSV persistence for attenuation-enabled light sources."""

import csv
from math import isfinite
from pathlib import Path
from tempfile import NamedTemporaryFile


def sqm_intensity(value):
    """Map SQM to the heat map's supported intensity range."""
    return (22 - min(22, max(16, value))) / 6


def sqm_color(value):
    """Keep the preview within the display palette for out-of-range readings."""
    bounded = min(22, max(16, value))
    red = 255 - int((bounded - 16) / 6 * 155)
    return f"#{red:02x}0000"


FIELDS = ["Latitude", "Longitude", "sqm_value2", "C1", "C2", "profile"]


def load_sources(path):
    """Read a complete session before changing any map markers."""
    sources = []
    with open(path, encoding="utf-8-sig", newline="") as saved:
        reader = csv.DictReader(saved, strict=True)
        if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames):
            raise ValueError("Missing light source columns")
        if len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError("Duplicate light source columns")
        for row in reader:
            try:
                if None in row:
                    raise ValueError
                lat, lon, sqm, c1, c2 = (float(row[key]) for key in FIELDS[:5])
                validate_source(lat, lon, sqm, c1, c2, row["profile"])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Invalid light source on line {reader.line_num}") from exc
            sources.append(((lat, lon), sqm, c1, c2, row["profile"]))
    return sources


def validate_source(lat, lon, value, first, second, profile):
    if not all(isfinite(v) for v in (lat, lon, value, first, second)):
        raise ValueError("Light source values must be finite")
    if not (-80 <= lat <= 84 and -180 <= lon <= 180 and first >= 0 and second >= 0):
        raise ValueError("Invalid UTM coordinates or attenuation coefficients")
    if profile is None:
        raise ValueError("Missing light source profile")


def save_sources(path, coordinates, values, c1, c2, profiles):
    rows = zip(coordinates, values, c1, c2, profiles, strict=True)
    path = Path(path)
    with NamedTemporaryFile("w", dir=path.parent, newline="", encoding="utf-8", delete=False) as saved:
        temporary = Path(saved.name)
    try:
        with temporary.open("w", newline="", encoding="utf-8") as saved:
            writer = csv.writer(saved)
            writer.writerow(FIELDS)
            for (lat, lon), value, first, second, profile in rows:
                validate_source(lat, lon, value, first, second, profile)
                writer.writerow([lat, lon, value, first, second, profile])
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
