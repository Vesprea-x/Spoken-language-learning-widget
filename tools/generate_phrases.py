"""Generate parallel everyday practice sentences from reviewed vocabulary and patterns."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
LANGS = ("en", "ja", "ko", "es")

def rows(name):
    category = ""
    for line in (HERE / name).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("@"):
            category = line[1:]
        elif line:
            fields = line.split("|")
            if len(fields) != 5 or not category:
                raise ValueError(line)
            yield category, fields

# The noun includes its article in Spanish. Korean suffixes follow 받침.
def korean_suffix(word, consonant, vowel):
    last = ord(word[-1])
    return consonant if 0xAC00 <= last <= 0xD7A3 and (last - 0xAC00) % 28 else vowel

NOUN_PATTERNS = [
    ("Where {be} {n}?", "{j}はどこですか？", "{k}{t} 어디에 있어요?", "¿Dónde {estar} {s}?", "{z}在哪里？"),
    ("I can't find {n}.", "{j}が見つかりません。", "{k}{o} 못 찾겠어요.", "No encuentro {s}.", "我找不到{z}了。"),
    ("Can you find {n}?", "{j}を見つけられますか？", "{k}{o} 찾을 수 있어요?", "¿Puedes encontrar {s}?", "你能找到{z}吗？"),
    ("I need {n}.", "{j}が必要です。", "{k}{t} 필요해요.", "Necesito {s}.", "我需要{z}。"),
    ("Please bring {n}.", "{j}を持ってきてください。", "{k}{o} 가져와 주세요.", "Trae {s}, por favor.", "请把{z}拿过来。"),
    ("Please put away {n}.", "{j}を片づけてください。", "{k}{o} 제자리에 놓아 주세요.", "Guarda {s}, por favor.", "请把{z}收好。"),
    ("Have you seen {n}?", "{j}を見ましたか？", "{k}{o} 봤어요?", "¿Has visto {s}?", "你见到{z}了吗？"),
    ("I forgot about {n}.", "{j}のことを忘れていました。", "{k}에 대해 잊고 있었어요.", "Me olvidé de {s}.", "我忘了{z}这回事。"),
    ("Let's check {n}.", "{j}を確認しましょう。", "{k}{o} 확인해 봐요.", "Revisemos {s}.", "我们检查一下{z}吧。"),
    ("Can I use {n}?", "{j}を使ってもいいですか？", "{k}{o} 써도 돼요?", "¿Puedo usar {s}?", "我可以用{z}吗？"),
    ("Do we need {n}?", "{j}は必要ですか？", "{k}{t} 필요한가요?", "¿Necesitamos {s}?", "我们需要{z}吗？"),
    ("I don't need {n} right now.", "今は{j}は必要ありません。", "지금은 {k}{t} 필요 없어요.", "Ahora no necesito {s}.", "我现在不需要{z}。"),
    ("Where did you put {n}?", "{j}をどこに置きましたか？", "{k}{o} 어디에 뒀어요?", "¿Dónde pusiste {s}?", "你把{z}放哪儿了？"),
    ("I don't know where {n} {endbe}.", "{j}がどこにあるかわかりません。", "{k}{t} 어디에 있는지 모르겠어요.", "No sé dónde {estar} {s}.", "我不知道{z}在哪里。"),
    ("Could you check {n}?", "{j}を確認してもらえますか？", "{k}{o} 확인해 주실래요?", "¿Puedes revisar {s}?", "你能检查一下{z}吗？"),
    ("Please take {n} with you.", "{j}を持っていってください。", "{k}{o} 챙겨 가세요.", "Lleva {s} contigo, por favor.", "请把{z}带上。"),
    ("Don't forget {n}.", "{j}を忘れないでください。", "{k}{o} 잊지 마세요.", "No olvides {s}.", "别忘了{z}。"),
    ("I want to look at {n}.", "{j}を見てみたいです。", "{k}{o} 보고 싶어요.", "Quiero ver {s}.", "我想看看{z}。"),
    ("Let's look for {n}.", "{j}を探しましょう。", "{k}{o} 찾아봐요.", "Busquemos {s}.", "我们找找{z}吧。"),
    ("Is it okay to move {n}?", "{j}を動かしてもいいですか？", "{k}{o} 옮겨도 돼요?", "¿Está bien mover {s}?", "可以挪动{z}吗？"),
    ("I still need to check {n}.", "まだ{j}を確認しないといけません。", "아직 {k}{o} 확인해야 해요.", "Todavía tengo que revisar {s}.", "我还得检查一下{z}。"),
    ("Can you show me {n}?", "{j}を見せてもらえますか？", "{k}{o} 보여 주실래요?", "¿Puedes mostrarme {s}?", "你能给我看看{z}吗？"),
    ("Let's make sure we have {n}.", "{j}があるか確認しましょう。", "{k}{t} 있는지 확인해 봐요.", "Asegurémonos de tener {s}.", "我们确认一下有没有{z}吧。"),
    ("I'll go get {n}.", "{j}を取ってきます。", "{k}{o} 가져올게요.", "Voy a buscar {s}.", "我去拿{z}。"),
]

ACTIVITY_PATTERNS = [
    ("It's time to {v}.", "そろそろ{j}時間です。", "이제 {k} 시간이에요.", "Es hora de {s}.", "该{z}了。"),
    ("I need to {v}.", "{j}必要があります。", "{k}가 필요해요.", "Necesito {s}.", "我需要{z}。"),
    ("I want to {v}.", "{wantja}。", "{stem}고 싶어요.", "Quiero {s}.", "我想{z}。"),
    ("I'm going to {v}.", "{j}予定です。", "곧 {future} 예정이에요.", "Voy a {s}.", "我打算{z}。"),
    ("It's important to {v}.", "{j}ことが大切です。", "{k}가 중요해요.", "Es importante {s}.", "{z}很重要。"),
    ("It's hard to {v}.", "{j}のは大変です。", "{k}가 어려워요.", "Es difícil {s}.", "{z}不容易。"),
    ("I like to {v}.", "{j}のが好きです。", "{k}를 좋아해요.", "Me gusta {s}.", "我喜欢{z}。"),
    ("I can {v}.", "{j}ことができます。", "{future} 수 있어요.", "Puedo {s}.", "我会{z}。"),
    ("I can't {v} right now.", "今は{j}ことができません。", "지금은 {future} 수 없어요.", "Ahora no puedo {s}.", "我现在没办法{z}。"),
    ("I'm thinking about whether to {v}.", "{j}かどうか考えています。", "{k}에 대해 생각하고 있어요.", "Estoy pensando si debo {s}.", "我在考虑要不要{z}。"),
    ("We talked about how to {v}.", "{j}方法について話しました。", "{k}에 대해 이야기했어요.", "Hablamos de cómo {s}.", "我们聊了聊怎么{z}。"),
    ("I forgot to {v}.", "{j}のを忘れました。", "{k}를 잊었어요.", "Me olvidé de {s}.", "我忘记{z}了。"),
]

def main():
    result = []
    for idx, line in enumerate((HERE / "original_english.txt").read_text(encoding="utf-8").splitlines(), 1):
        text, zh = line.split("|")
        result.append(dict(id=f"en-{idx:03}", language="en", category="聊天娱乐", text=text, translation=zh))
    for idx, (category, fields) in enumerate(rows("vocabulary.txt")):
        en, ja, ko, es, zh = fields
        es = {"levantarse": "levantarme", "despertarse": "despertarme",
              "vestirse": "vestirme", "estirarse": "estirarme",
              "dormirme": "dormirme"}.get(es, es)
        t = korean_suffix(ko, "은", "는")
        o = korean_suffix(ko, "을", "를")
        estar = "están" if es.startswith(("los ", "las ")) else "está"
        for p, pattern in enumerate(NOUN_PATTERNS):
            plural = en in ("headphones", "scissors", "glasses")
            values = dict(n="the " + en, j=ja, k=ko, s=es, z=zh, t=t, o=o, estar=estar,
                          be="are" if plural else "is", endbe="are" if plural else "is")
            texts = [part.format(**values) for part in pattern]
            for lang, text in zip(LANGS, texts):
                result.append(dict(id=f"{lang}-n{idx:03}-{p:02}", language=lang,
                                   category=category, text=text, translation=texts[4]))
    for idx, (category, fields) in enumerate(rows("activities.txt")):
        en, ja, ko, es, zh = fields
        for p, pattern in enumerate(ACTIVITY_PATTERNS):
            stem = ko[:-1] if ko.endswith("기") else ko
            last = ord(stem[-1])
            batchim = (last - 0xAC00) % 28
            future = stem if batchim == 8 else (stem[:-1] + chr(last + 8) if batchim == 0 else stem + "을")
            ichidan = ("起きる", "着替える", "開ける", "食べる", "入れる", "見る", "寝る", "浴びる")
            if ja.endswith("する"):
                wantja = ja[:-2] + "したいです"
            elif ja.endswith(ichidan):
                wantja = ja[:-1] + "たいです"
            else:
                endings = {"う":"い", "く":"き", "ぐ":"ぎ", "す":"し", "つ":"ち", "ぬ":"に", "ぶ":"び", "む":"み", "る":"り"}
                wantja = ja[:-1] + endings[ja[-1]] + "たいです"
            values = dict(v=en, j=ja, k=ko, s=es, z=zh, stem=stem, future=future, wantja=wantja)
            texts = [part.format(**values) for part in pattern]
            for lang, text in zip(LANGS, texts):
                result.append(dict(id=f"{lang}-a{idx:03}-{p:02}", language=lang,
                                   category=category, text=text, translation=texts[4]))
    for idx, (category, fields) in enumerate(rows("conversations.txt")):
        *texts, zh = fields
        for lang, text in zip(LANGS, texts):
            result.append(dict(id=f"{lang}-c{idx:03}", language=lang,
                               category=category, text=text, translation=zh))
    (ROOT / "phrases.json").write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Generated {len(result)} sentences, {len(result) // len(LANGS)} per language")

if __name__ == "__main__":
    main()
