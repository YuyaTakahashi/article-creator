#!/usr/bin/env python3
"""書き上がった記事を、GPT に「平易な表現に書き直して」とだけ頼んで平易にする（2026-11-29・v29）。

yuya が ChatGPT に短く頼んで直した版が、ルールを積んだ生成より平易だったため、API で再現する。
API（gpt-6.1-sol）では「添削して」だと軽い校正で終わり、「平易な表現に書き直して」で平易さが近づいた（experiments/rewrite-lbt-2026-11-29）。
ルールは渡さない。渡すのは体裁を壊さないためのお願いだけ。
添削で台帳に無い推論が入ることがあるので、このあと必ず Step 6（出典台帳と成立条件での照合）をかけ直す。

使い方: python3 scripts/gpt_edit.py drafts/{用語}.md [--model gpt-6.1-sol] [--out 出力先]（既定は上書き）
"""
import argparse, json, os, re, sys, urllib.request
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
import token_log
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SPLIT = "-- wp分割ライン--"
ASK_WORD = "平易な表現に書き直して"
ASK_NOTE = (
       "（体裁のお願い：`英字¥カタカナ¥` の読みがな記法、`-- wp分割ライン--` の行、`## ` の見出しの数と順番はそのまま残してください。"
       "添削した全文だけを返してください）\n\n")


def load_env():
    for line in (REPO / ".env").read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def chat(model, text):
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps({"model": model, "messages": [{"role": "user", "content": text}]}).encode(),
        headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        res = json.load(r)
    token_log.record("gpt_edit.py", model, res.get("usage"))
    return res["choices"][0]["message"]["content"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--model", default="gpt-6.1-sol")
    ap.add_argument("--out")
    ap.add_argument("--ask", default=ASK_WORD, help="GPT への頼み方（既定は「平易な表現に書き直して」）")
    a = ap.parse_args()
    load_env()
    src = Path(a.path)
    text = src.read_text()
    m = re.match(r"^---\n.*?\n---\n", text, re.S)
    front, body = (m.group(0), text[m.end():]) if m else ("", text)

    edited = chat(a.model, a.ask + "\n\n" + ASK_NOTE + body.strip()).strip()
    edited = re.sub(r"^```(?:markdown|md)?\n|\n```$", "", edited)   # コードブロックで囲まれて返ったとき
    if SPLIT not in edited or edited.count("\n## ") < body.count("\n## ") - 1:
        sys.exit("止めた: 添削の結果で分割ラインか見出しが崩れた。元のファイルは触っていない")

    ex = re.search(r"^## 最小限の説明\s*\n+(.+?)\s*$", edited, re.M)
    if front and ex:
        front = re.sub(r'^excerpt: .*$', 'excerpt: "' + ex.group(1).strip().replace('"', "'") + '"', front, flags=re.M)
    if front:
        front = re.sub(r"^edited_by: .*\n", "", front, flags=re.M)
        front = front[:-4] + f"edited_by: \"{a.model}（添削）\"\n---\n"
    out = Path(a.out) if a.out else src
    out.write_text(front + "\n" + edited + "\n")
    print(f"添削した: {out}（model={a.model}）")


if __name__ == "__main__":
    main()
