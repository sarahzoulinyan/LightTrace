"""CSV persistence for attenuation-enabled light sources."""

import csv
from pathlib import Path
from tempfile import NamedTemporaryFile


def sqm_color(value):
    """Keep the preview within the display palette for out-of-range readings."""
    bounded = min(22, max(16, value))
    red = 255 - int((bounded - 16) / 6 * 155)
    return f"#{red:02x}0000"


def save_sources(path, coordinates, values, c1, c2, profiles):
    rows = zip(coordinates, values, c1, c2, profiles, strict=True)
    path = Path(path)
    with NamedTemporaryFile("w", dir=path.parent, newline="", encoding="utf-8", delete=False) as saved:
        temporary = Path(saved.name)
    try:
        with temporary.open("w", newline="", encoding="utf-8") as saved:
            writer = csv.writer(saved)
            writer.writerow(["Latitude", "Longitude", "sqm_value2", "C1", "C2", "profile"])
            for (lat, lon), value, first, second, profile in rows:
                writer.writerow([lat, lon, value, first, second, profile])
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
