"""Reprend la collecte par fenêtres civiles jusqu'à la date de fin exclue."""
import argparse
import json
from datetime import UTC, date, datetime, time
from zoneinfo import ZoneInfo

from scripts.ingestion.capture_entsoe_load import PRODUCTS, STORE, capture
from scripts.ingestion.weather_storage import digest


def windows(start, end):
    while start < end:
        stop = min(end, date(start.year + 1, 1, 1))
        if (stop - start).days > 365:
            stop = date(start.year, 7, 1)
        yield start, stop
        start = stop


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=date.fromisoformat, required=True)
    parser.add_argument("--end", type=date.fromisoformat, required=True)
    args = parser.parse_args()
    if args.end <= args.start:
        parser.error("La fin doit suivre le début")
    completed = set()
    for path in STORE.glob("[!.]*/receipt.json"):
        receipt = json.loads(path.read_bytes())
        if digest(path) != path.parent.name or digest(path.parent / "load.xml") != receipt["sha256"]:
            raise ValueError(f"Archive altérée : {path.parent.name}")
        params = receipt["params"]
        completed.add((receipt["product"], params["periodStart"], params["periodEnd"]))
    errors = 0
    for start, end in windows(args.start, args.end):
        bounds = [datetime.combine(d, time.min, ZoneInfo("Europe/Zurich")).astimezone(UTC)
                  .strftime("%Y%m%d%H%M") for d in (start, end)]
        for product in PRODUCTS:
            if (product, *bounds) in completed:
                continue
            try:
                capture(product, start, end)
                print(product, start, end, "OK", flush=True)
            except (RuntimeError, ValueError) as error:
                errors += 1
                print(product, start, end, str(error), flush=True)
    if errors:
        raise SystemExit(f"{errors} fenêtre(s) à reprendre")


if __name__ == "__main__":
    main()
