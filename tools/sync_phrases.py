"""Validate the source phrase bank and synchronize bundled copies."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESTINATIONS = [
    ROOT / "android/app/src/main/assets/phrases.json",
    ROOT / "ios/Shared/phrases.json",
]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raw = (ROOT / "phrases.json").read_bytes()
    phrases = json.loads(raw.decode("utf-8"))
    if not isinstance(phrases, list) or not phrases:
        raise SystemExit("Phrase bank must be a nonempty array")
    ids = set()
    for phrase in phrases:
        for key in ("id", "language", "text", "translation"):
            if not isinstance(phrase.get(key), str) or not phrase[key].strip():
                raise SystemExit(f"Invalid field: {key}")
        if phrase["id"] in ids:
            raise SystemExit(f"Duplicate ID: {phrase['id']}")
        ids.add(phrase["id"])
    for path in DESTINATIONS:
        if args.check:
            if not path.exists() or path.read_bytes() != raw:
                raise SystemExit(f"Out of sync: {path}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
    print(f"Validated {len(phrases)} phrases")

if __name__ == "__main__":
    main()
