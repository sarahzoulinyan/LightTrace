"""CSV persistence for attenuation-enabled light sources."""

import csv


def save_sources(path, coordinates, values, c1, c2, profiles):
    rows = zip(coordinates, values, c1, c2, profiles, strict=True)
    with open(path, "w", newline="", encoding="utf-8") as saved:
        writer = csv.writer(saved)
        writer.writerow(["Latitude", "Longitude", "sqm_value2", "C1", "C2", "profile"])
        for (lat, lon), value, first, second, profile in rows:
            writer.writerow([lat, lon, value, first, second, profile])
