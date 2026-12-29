"""Run the official leaderboard code (the public GIFT-Eval-CTX Space) on a local folder with eval/*/ entries.

  python scripts/official_leaderboard.py --space SPACE_CHECKOUT --data FOLDER_WITH_EVAL > out.json

Prints {"summaries": {term: {method: value}}, "stats": {...}} exactly as the Space computes them.
Used by scripts/leaderboard_entry.py to check our scoring and our new entry against the official code.
"""
import argparse
import json
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--space", type=Path, required=True, help="checkout of huggingface.co/spaces/Salesforce/GIFT-Eval-CTX")
    parser.add_argument("--data", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.space.resolve()))
    from src.leaderboard import build_payload           # the Space's own code, unchanged
    payload = build_payload(args.data.resolve(), source={"kind": "local"})
    json.dump({"summaries": payload["summaries"], "stats": payload["stats"], "methods": payload["methods"]}, sys.stdout)


if __name__ == "__main__":
    main()
