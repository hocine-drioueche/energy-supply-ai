"""Lancer depuis le dépôt : .venv/bin/python -m streamlit run app/dashboard.py."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.dashboard.ui import main

if __name__ == '__main__':
    main()
