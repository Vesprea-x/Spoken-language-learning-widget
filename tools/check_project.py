"""Check bundled data and native XML files without mobile SDKs."""
from pathlib import Path
from collections import Counter
import json
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, str(ROOT / "tools/sync_phrases.py"), "--check"], check=True)
phrases = json.loads((ROOT / "phrases.json").read_text(encoding="utf-8"))
counts = Counter(p["language"] for p in phrases)
for language, count in sorted(counts.items()):
    texts = [p["text"] for p in phrases if p["language"] == language]
    if len(set(texts)) != count:
        raise SystemExit(f"Duplicate text in {language}")
    print(f"{language}: {count} unique sentences")
for path in (ROOT / "ios/App/Assets.xcassets").rglob("Contents.json"):
    json.loads(path.read_text(encoding="utf-8"))
for pattern in ("android/**/*.xml", "ios/**/*.plist", "ios/**/*.entitlements"):
    for path in ROOT.glob(pattern):
        ET.parse(path)
print("Native XML files parsed successfully")
