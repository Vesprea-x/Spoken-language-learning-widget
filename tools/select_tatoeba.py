"""Select conversational Tatoeba sentences with direct Mandarin translations.

Requires the exports from download_tatoeba.py and opencc-python-reimplemented.
"""
import bz2
import collections
import json
import random
import re
import sys
import tarfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".corpus-cache"
sys.path.insert(0, str(CACHE / "vendor"))
from opencc import OpenCC

LANGS = {"eng": "en", "jpn": "ja", "kor": "ko", "spa": "es"}
SIGNALS = {
    "eng": ("i'm", "i'll", "i've", "i'd", "don't", "can't", "you're", "that's", "what", "how", "let's", "could you", "do you", "we're", "it's", "didn't", "won't"),
    "jpn": ("かな", "だよ", "だね", "って", "よね", "じゃ", "ちょっと", "なんで", "どうして", "ませんか", "の？", "よ！"),
    "kor": ("어요", "아요", "해요", "예요", "네요", "까요", "세요", "잖아", "거야", "했어", "않아", "할래", "뭐야"),
    "spa": ("qué", "cómo", "puedes", "quiero", "no sé", "está", "vamos", "tengo", "creo", "oye", "bien", "por qué"),
}
TOPICS = {
    "起床穿衣": ("wake up", "get dressed", "clothes", "bed", "起き", "着替", "일어나", "옷", "vestir", "cama"),
    "洗漱": ("brush my teeth", "shower", "wash my face", "歯", "シャワー", "양치", "샤워", "ducha", "dientes"),
    "吃饭做饭": ("breakfast", "lunch", "dinner", "cook", "hungry", "coffee", "eat", "食べ", "料理", "ご飯", "コーヒー", "밥", "먹", "커피", "comer", "comida", "café", "cena"),
    "工作学习": ("work", "meeting", "boss", "report", "study", "office", "学校", "仕事", "会議", "勉強", "회사", "회의", "공부", "trabajo", "reunión", "estudi"),
    "出行": ("bus", "train", "airport", "drive", "traffic", "station", "trip", "電車", "駅", "旅行", "버스", "기차", "여행", "viaje", "tren", "autobús"),
    "家务": ("clean", "laundry", "dishes", "掃除", "洗濯", "청소", "빨래", "limpiar", "lavar la ropa"),
    "购物理财": ("buy", "price", "money", "cost", "pay", "cheap", "買", "お金", "値段", "돈", "가격", "compr", "dinero", "precio"),
    "健康休息": ("tired", "sick", "sleep", "headache", "doctor", "rest", "疲", "病", "寝", "아파", "피곤", "잠", "cansad", "dorm", "médico"),
    "家人朋友": ("friend", "family", "mother", "father", "sister", "brother", "友達", "家族", "母", "친구", "가족", "엄마", "amigo", "familia", "mamá"),
    "天气闲聊": ("weather", "rain", "snow", "cold outside", "sunny", "天気", "雨", "雪", "날씨", "비가", "clima", "lluvia", "nieve"),
    "情绪感受": ("feel", "worried", "happy", "sad", "angry", "気持ち", "心配", "嬉", "기분", "걱정", "행복", "feliz", "siento", "preocup"),
    "兴趣爱好": ("movie", "music", "game", "hobby", "film", "映画", "音楽", "게임", "영화", "음악", "música", "película", "juego"),
}

def clean(text):
    return unicodedata.normalize("NFKC", text).strip().replace("’", "'")

def eligible(lang, text):
    if re.search(r"[\[\]{}<>@#:/\\\n\r]|https?|\d", text):
        return False
    if not text.endswith((".", "?", "!", "。", "？", "！")):
        return False
    if text.count(",") >= 2 or text.count("、") >= 3:
        return False
    if re.search(r"\b(fuck\w*|shit\w*|motherfuck\w*)\b", text, re.I):
        return False
    if lang in ("eng", "spa"):
        words = re.findall(r"[\wÀ-ÿ]+(?:'[\wÀ-ÿ]+)?", text)
        if not 3 <= len(words) <= 17:
            return False
        if any(w[0].isupper() and w != "I" and not w.startswith("I'") for w in words[1:]):
            return False
    elif not (3 if lang == "kor" else 5) <= len(text) <= 36:
        return False
    return True

def score(lang, text):
    low = text.lower()
    score = sum(3 for s in SIGNALS[lang] if s in low) + (2 if "?" in text or "？" in text else 0)
    if lang == "jpn" and ("です" in text or "ます" in text):
        score += 1
    ending = text.rstrip(".?!。！？ ")
    if lang == "jpn" and ending.endswith(("だよ", "だね", "よね", "かな", "ませんか", "なの", "じゃない")):
        score += 8
    if lang == "kor" and ending.endswith(("요", "어", "아", "야", "죠", "까", "니", "네", "줘", "자")):
        score += 10
    return score

def signatures(lang, text):
    low = re.sub(r"[^\w\s']", "", text.lower()).strip()
    units = list(low) if lang == "jpn" else low.split()
    limit = 6 if lang == "jpn" else 2
    join = "" if lang == "jpn" else " "
    minimum = 4 if lang == "jpn" else (1 if lang == "kor" else 2)
    for n in range(1, min(limit, len(units) - minimum) + 1):
        for i in range(len(units) - n + 1):
            if lang == "kor" and len(units) == 2:
                if i != 0 or not units[0].endswith(("을", "를", "은", "는", "이", "가")):
                    continue
            yield join.join(units[:i] + ["*"] + units[i+n:])

def category(text):
    low = text.lower()
    for topic, terms in TOPICS.items():
        if any(term in low for term in terms):
            return topic
    return "日常交流"

def main():
    cc = OpenCC("t2s")
    chinese = {}
    candidates = {}
    english_ids = set()
    for lang in ("cmn", *LANGS):
        with bz2.open(CACHE / f"{lang}.bz2", "rt", encoding="utf-8") as f:
            for line in f:
                fields = line.rstrip("\n").split("\t")
                if len(fields) < 4:
                    continue
                sid, _, raw, author = fields[:4]
                if lang == "eng":
                    english_ids.add(int(sid))
                text = clean(raw)
                if lang == "cmn":
                    if 2 <= len(text) <= 65 and not re.search(r"[<>\n]|https?", text):
                        chinese[int(sid)] = (text, author)
                elif eligible(lang, text):
                    candidates[int(sid)] = (lang, text, author)
    links, english_chinese, pivots = {}, {}, collections.defaultdict(list)
    with tarfile.open(CACHE / "links.tar.bz2", "r|bz2") as archive:
        member = next(iter(archive))
        for line in archive.extractfile(member):
            a, b = map(int, line.split())
            if a in candidates and b in chinese:
                links.setdefault(a, b)
            if a in english_ids and b in chinese:
                english_chinese.setdefault(a, b)
            if a in candidates and candidates[a][0] != "eng" and b in english_ids:
                pivots[a].append(b)
    pools = collections.defaultdict(list)
    rng = random.Random(408)
    for sid, (lang, text, author) in candidates.items():
        cid = links.get(sid)
        via = None
        if cid is None:
            for eid in pivots.get(sid, []):
                if eid in english_chinese:
                    cid, via = english_chinese[eid], eid
                    break
        if cid is not None:
            pools[lang].append((sid, cid, text, author, via))
    result = []
    for lang, code in LANGS.items():
        pool = pools[lang]
        rng.shuffle(pool)
        pool.sort(key=lambda row: -score(lang, row[2]))
        seen, patterns = set(), set()
        selected = []
        pool.sort(key=lambda row: -(score(lang, row[2]) - (2 if row[4] is not None else 0)))
        for sid, cid, text, author, via in pool:
            norm = re.sub(r"\W+", "", text.lower())
            if norm in seen:
                continue
            sig = set(signatures(lang, text))
            if sig & patterns:
                continue
            translation, translator = chinese[cid]
            translation = cc.convert(translation).translate(str.maketrans({",": "，", "?": "？", "!": "！"}))
            selected.append(dict(id=f"tatoeba-{sid}", language=code, category=category(text),
                                 text=text, translation=translation, sourceId=sid, author=author,
                                 translationId=cid, translationAuthor=translator,
                                 translationViaEnglishId=via))
            seen.add(norm)
            patterns.update(sig)
            if len(selected) == 3500:
                break
        print(lang, "linked", len(pool), "selected", len(selected), flush=True)
        if len(selected) < 3000:
            raise SystemExit(f"Insufficient diverse sentences for {lang}")
        rng.shuffle(selected)
        result.extend(selected)
    (ROOT / "phrases.json").write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
