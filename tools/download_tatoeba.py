"""Download Tatoeba's public sentence and translation-link exports."""
from pathlib import Path
from urllib.request import urlretrieve

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".corpus-cache"
BASE = "https://downloads.tatoeba.org/exports/"
FILES = {f"{lang}.bz2": f"per_language/{lang}/{lang}_sentences_detailed.tsv.bz2"
         for lang in ("eng", "jpn", "kor", "spa", "cmn")}
FILES["links.tar.bz2"] = "links.tar.bz2"

def main():
    CACHE.mkdir(exist_ok=True)
    for name, remote in FILES.items():
        target = CACHE / name
        if target.exists():
            continue
        partial = CACHE / (name + ".part")
        print("Downloading", name, flush=True)
        urlretrieve(BASE + remote, partial)
        partial.replace(target)

if __name__ == "__main__":
    main()
