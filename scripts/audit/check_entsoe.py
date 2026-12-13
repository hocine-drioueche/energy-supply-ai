"""Sonde ponctuelle. Émet uniquement des métadonnées XML autorisées."""
import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

CH = "10YCH-SWISSGRIDZ"
FR = "10YFR-RTE------C"
QUERIES = {
    "actual": dict(documentType="A65", processType="A16", outBiddingZone_Domain=CH),
    "forecast": dict(documentType="A65", processType="A01", outBiddingZone_Domain=CH),
    "price": dict(documentType="A44", in_Domain=CH, out_Domain=CH),
    "generation": dict(documentType="A75", processType="A16", in_Domain=CH),
    "FR_to_CH": dict(documentType="A11", in_Domain=CH, out_Domain=FR),
}


def token():
    value = os.getenv("ENTSOE_API_TOKEN")
    if value:
        return value
    for line in Path(".env").read_text().splitlines():
        match = re.fullmatch(r"\s*(?:export\s+)?ENTSOE_API_TOKEN\s*=\s*(.*?)\s*", line)
        if match:
            return match[1].strip("'\042")
    return ""


def main():
    key = token()
    if not key:
        sys.exit("Configuration ENTSO-E absente")
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", default="202501152300")
    parser.add_argument("--end", default="202501162300")
    parser.add_argument("--timeout", type=int, default=25)
    args = parser.parse_args()
    for name, params in QUERIES.items():
        result = dict(query=name, params=params, start=args.start, end=args.end)
        try:
            response = requests.get("https://web-api.tp.entsoe.eu/api", params={
                **params, "periodStart": result["start"], "periodEnd": result["end"],
                "securityToken": key}, timeout=args.timeout, allow_redirects=False)
            result["http"] = response.status_code
            root = ET.fromstring(response.content)
            result["document"] = root.tag.split("}")[-1]
            for tag in ("revisionNumber", "createdDateTime", "resolution", "quantity_Measure_Unit.name",
                        "currency_Unit.name", "price_Measure_Unit.name", "curveType", "code", "type"):
                result[tag] = sorted({e.text for e in root.findall(".//{*}"+tag) if e.text})
            result["points"] = len(root.findall(".//{*}Point"))
        except (requests.RequestException, ET.ParseError) as error:
            result["error"] = type(error).__name__
        print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
