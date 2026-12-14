"""Interface CLI locale ; les rapports sont créés dans de nouveaux dossiers UTC."""
import argparse
import asyncio
from datetime import UTC, datetime
import json

from scripts.dashboard.catalog import ROOT
from scripts.copilot.engine import Copilot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('question')
    parser.add_argument('--openai', action='store_true', help='Transmettre la question et les méthodes générales à OpenAI.')
    args = parser.parse_args()
    try:
        report = asyncio.run(Copilot().ask({'question': args.question, 'mode': 'openai' if args.openai else 'local'}))
        target = ROOT / 'reports/phase10/conversations' / datetime.now(UTC).strftime('%Y%m%dT%H%M%S%fZ')
        target.mkdir(parents=True, exist_ok=False)
        (target / 'response.md').write_text(report['markdown'])
        (target / 'response.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
        print(json.dumps({'status': report['status'], 'report': str((target / 'response.md').relative_to(ROOT))}, ensure_ascii=False))
    except Exception:
        print(json.dumps({'status': 'unavailable', 'message': 'Copilot local indisponible ; aucune entrée brute affichée.'}))
        raise SystemExit(1) from None


if __name__ == '__main__':
    main()
