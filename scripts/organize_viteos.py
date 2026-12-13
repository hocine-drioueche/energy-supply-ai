
from pathlib import Path
import hashlib
import shutil
import re
import argparse

SOURCE = Path.home() / "documents_projet" / "documents"
DESTINATION = (
    Path(__file__).resolve().parents[1]
    / "data" / "raw" / "viteos"
)

parser = argparse.ArgumentParser()
parser.add_argument("--apply", action="store_true")
args = parser.parse_args()


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def classify(name):
    n = name.lower()

    # Documents hors perimetre : eau
    if re.search(r"(?<![a-z])eau(?![a-z])", n):
        return "HORS_PERIMETRE"

    # Rapports
    if "rapport" in n:
        return "reports"

    # Tarifs de reprise
    if n.startswith(("e_production", "tarifs-de-reprise")):
        return "tariffs/feed_in"

    # Tarifs gaz
    if "tarif" in n and "gaz" in n:
        return "tariffs/gas"

    # Tarifs electricite
    if n.startswith((
        "tarifs-electri",
        "tarfis-electri"
    )):
        return "tariffs/electricity"

    # Frais administratifs
    if "admin" in n:
        return "tariffs/administrative"

    # Raccordement
    if "raccordement" in n:
        return "tariffs/connection"

    # Mobilite electrique
    if "tarif" in n and "borne" in n:
        return "tariffs/mobility"

    if "borne" in n:
        return "documentation/mobility"

    # Installations electriques
    if "installation-elec" in n:
        return "documentation/electrical_installations"

    # Compteurs
    if "releve-dindex" in n:
        return "documentation/metering"

    # Contracting
    if "contracting" in n:
        return "documentation/contracting"

    # Pompes a chaleur
    if "pac" in n:
        return "documentation/heat_pumps"

    # Photovoltaique
    if "photovolta" in n or "_pv" in n:
        return "documentation/photovoltaic"

    # Documentation institutionnelle
    if "communique" in n or "engagement" in n:
        return "documentation/corporate"

    return "A_VERIFIER"


if not SOURCE.is_dir():
    raise SystemExit(f"Dossier introuvable : {SOURCE}")

files = sorted(
    (
        p for p in SOURCE.rglob("*")
        if p.is_file()
        and not p.name.endswith(":Zone.Identifier")
    ),
    key=lambda p: (
        bool(re.search(r"\(\d+\)", p.stem)),
        str(p)
    )
)

seen = set()

stats = {
    "unique": 0,
    "duplicate": 0,
    "excluded": 0,
    "review": 0,
    "classified": 0,
    "copied": 0,
    "existing": 0,
    "conflict": 0,
}

print("MODE :", "COPIE" if args.apply else "SIMULATION")
print("=" * 70)

for path in files:
    digest = sha256(path)

    if digest in seen:
        print(f"[DOUBLON] {path.name}")
        stats["duplicate"] += 1
        continue

    seen.add(digest)
    stats["unique"] += 1

    category = classify(path.name)

    if category == "HORS_PERIMETRE":
        print(f"[EXCLU] {path.name}")
        stats["excluded"] += 1
        continue

    if category == "A_VERIFIER":
        print(f"[A VERIFIER] {path.name}")
        stats["review"] += 1
        continue

    stats["classified"] += 1
    target = DESTINATION / category / path.name

    print(f"[CLASSE] {path.name}")
    print(f"         -> {category}/")

    if target.exists():
        if sha256(target) == digest:
            stats["existing"] += 1
        else:
            print("         [CONFLIT] Aucun ecrasement")
            stats["conflict"] += 1
        continue

    if args.apply:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)

        if sha256(target) != digest:
            raise RuntimeError(f"Copie non conforme : {target}")

        stats["copied"] += 1

print("\n" + "=" * 70)
print("BILAN")
print("=" * 70)

for key, value in stats.items():
    print(f"{key:15s} : {value}")
