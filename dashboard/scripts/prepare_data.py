from __future__ import annotations

import csv
import json
import math
import sys
import zipfile
from collections import defaultdict
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = ROOT / "files"
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "src" / "data" / "generated"
GRID_DEGREES = 0.1
EPOCH = date(2019, 1, 1)


def confidence_code(value: str) -> str:
    return value if value in {"l", "n", "h"} else "u"


def main() -> None:
    zip_files = sorted(SOURCE_DIR.glob("*.zip"))
    if len(zip_files) != 1:
        raise RuntimeError(f"Expected exactly one source ZIP in {SOURCE_DIR}, found {len(zip_files)}")

    daily = defaultdict(
        lambda: {
            "count": 0,
            "frp_sum": 0.0,
            "frp_max": 0.0,
            "confidence": defaultdict(int),
            "day": 0,
            "night": 0,
        }
    )
    grids = defaultdict(lambda: defaultdict(lambda: [0, 0.0, 0.0]))
    total = 0

    with zipfile.ZipFile(zip_files[0]) as archive:
        csv_names = [name for name in archive.namelist() if name.lower().endswith(".csv")]
        for name in csv_names:
            with archive.open(name) as source:
                rows = csv.DictReader((line.decode("utf-8-sig") for line in source))
                for row in rows:
                    observed = date.fromisoformat(row["acq_date"])
                    frp = float(row["frp"])
                    latitude = float(row["latitude"])
                    longitude = float(row["longitude"])
                    iso_date = observed.isoformat()

                    item = daily[iso_date]
                    item["count"] += 1
                    item["frp_sum"] += frp
                    item["frp_max"] = max(item["frp_max"], frp)
                    item["confidence"][confidence_code(row.get("confidence", ""))] += 1
                    if row.get("daynight") == "D":
                        item["day"] += 1
                    elif row.get("daynight") == "N":
                        item["night"] += 1

                    day_offset = (observed - EPOCH).days
                    lat_bin = math.floor((latitude + 90) / GRID_DEGREES)
                    lon_bin = math.floor((longitude + 180) / GRID_DEGREES)
                    cell = grids[observed.year][(day_offset, lat_bin, lon_bin)]
                    cell[0] += 1
                    cell[1] += frp
                    cell[2] = max(cell[2], frp)
                    total += 1

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    daily_rows = []
    for iso_date, item in sorted(daily.items()):
        daily_rows.append(
            {
                "date": iso_date,
                "count": item["count"],
                "frpSum": round(item["frp_sum"], 2),
                "frpMax": round(item["frp_max"], 2),
                "low": item["confidence"]["l"],
                "nominal": item["confidence"]["n"],
                "high": item["confidence"]["h"],
                "day": item["day"],
                "night": item["night"],
            }
        )

    summary = {
        "meta": {
            "source": "NASA FIRMS VIIRS NOAA-20",
            "firstDate": daily_rows[0]["date"],
            "lastDate": daily_rows[-1]["date"],
            "days": len(daily_rows),
            "detections": total,
            "gridDegrees": GRID_DEGREES,
        },
        "daily": daily_rows,
    }
    (OUTPUT_DIR / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )

    for year, cells in sorted(grids.items()):
        records = []
        for (day_offset, lat_bin, lon_bin), values in sorted(cells.items()):
            latitude = round(-90 + (lat_bin + 0.5) * GRID_DEGREES, 2)
            longitude = round(-180 + (lon_bin + 0.5) * GRID_DEGREES, 2)
            count, frp_sum, frp_max = values
            records.append([day_offset, latitude, longitude, count, round(frp_sum, 1), round(frp_max, 1)])
        (OUTPUT_DIR / f"grid-{year}.json").write_text(
            json.dumps(records, separators=(",", ":")), encoding="utf-8"
        )

    print(
        f"Prepared {total:,} detections across {len(daily_rows):,} days and {len(grids)} yearly grid files",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
