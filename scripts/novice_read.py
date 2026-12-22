#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""前提知識ゼロの読者として記事を読ませ、詰まった箇所と分かった箇所を書き出す（2026-12-13・v32、2026-12-20・v33）。

書いた側（Claude）は、自分が知っている前提を読者も知っていると思い込む。2026-12 の層正規化では、
「値」「計算」「段」のように日常語でも中の物を指す語で、yuya が1語ずつ止まった。
書き手と別のモデルに、AI・統計の知識がない読者として冒頭から読ませ、詰まりを人の代わりに拾う。

読み手は書き直し案を出さない。詰まりの種類（語・つながり・なぜ・行き先）と、分かった箇所、
読み終えて頭に残ったことだけを返す。直すのは article-creator の Step 9.6（prompts/02_polishing.md の P8）。

v34: 詰まりと一緒に「なくても分かった文」も挙げさせ、2回とも挙がった文を「削る候補」として出す。

v33: 読み手役を既定で2回、別々に読ませ、2回とも出た詰まりだけを「直す詰まり」として先頭に出す。
同じ記事でも1回ごとに詰まりの数がぶれる（ヒューマン・アウト・オブ・ザ・ループで 9件と11件）ため、
1回だけ出た詰まりを全部直すと、読み手役のぶれを追いかけることになる。2回の突き合わせも別の呼び出しで行う。

使い方: python3 scripts/novice_read.py drafts/{用語}.md [--runs 2] [--model gpt-6.1-sol] [--out 出力先]
既定の出力先: pipeline/novice/{用語}.md（同じ用語で2回目を回すと _2 を付けて残す）
"""
import argparse, json, os, re, sys, urllib.request
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
import token_log
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PROMPT = REPO / "prompts/04_novice_reader.md"
MERGE_PROMPT = REPO / "prompts/05_novice_merge.md"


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
    token_log.record("novice_read.py", model, res.get("usage"))
    return res["choices"][0]["message"]["content"]


def to_reader_text(md):
    """フロントマターと読みがな記法を外し、読者が見る形に近づける。"""
    md = re.sub(r"^---\n.*?\n---\n", "", md, flags=re.S)
    md = md.replace("-- wp分割ライン--", "")
    md = re.sub(r"([A-Za-z.]+)¥([^¥]+)¥", r"\1（\2）", md)
    return md.strip()


def strip_fence(text):
    return re.sub(r"^```(?:markdown|md)?\n|\n```$", "", text.strip())


def table_rows(text, heading):
    """heading の節にある表の行（見出し行・区切り行を除く）を返す。"""
    m = re.search(rf"## {heading}\n(.*?)(?=\n## |\Z)", text, flags=re.S)
    if not m:
        return []
    return [l for l in m.group(1).splitlines()
            if l.startswith("|") and not l.startswith("|---") and "位置" not in l]


def read_once(model, prompt):
    result = strip_fence(chat(model, prompt))
    if "## 詰まった箇所" not in result:
        raise RuntimeError("読み手役の出力に「詰まった箇所」が無い")
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--model", default="gpt-6.1-sol")
    ap.add_argument("--runs", type=int, default=2, help="読み手役に別々に読ませる回数（既定2。1なら突き合わせをしない）")
    ap.add_argument("--out")
    a = ap.parse_args()
    load_env()
    src = Path(a.path)
    article = to_reader_text(src.read_text())
    prompt = PROMPT.read_text().replace("{article}", article)

    with ThreadPoolExecutor(max_workers=a.runs) as ex:
        try:
            runs = list(ex.map(lambda _: read_once(a.model, prompt), range(a.runs)))
        except RuntimeError as e:
            sys.exit(f"止めた: {e}。出力は保存していない")

    if a.runs >= 2:
        merge = MERGE_PROMPT.read_text().replace("{article}", article).replace(
            "{runs}", "\n\n".join(f"### 読み{i + 1}回目\n\n{r}" for i, r in enumerate(runs)))
        merged = strip_fence(chat(a.model, merge))
        if "## 直す詰まり" not in merged:
            sys.exit("止めた: 突き合わせの出力に「直す詰まり」が無い。出力は保存していない")
    else:
        merged = "## 直す詰まり\n\n" + "\n".join(
            l for l in runs[0].split("## 分かった箇所")[0].splitlines()[1:])

    if a.out:
        out = Path(a.out)
    else:
        d = REPO / "pipeline/novice"
        d.mkdir(parents=True, exist_ok=True)
        out = d / f"{src.stem}.md"
        n = 2
        while out.exists():
            out = d / f"{src.stem}_{n}.md"
            n += 1
    body = f"# 読み手役チェック：{src.stem}（model={a.model}・{a.runs}回）\n\n{merged}\n"
    for i, r in enumerate(runs):
        body += f"\n---\n\n# 読み{i + 1}回目の全文\n\n{r}\n"
    out.write_text(body)

    fix = table_rows(merged, "直す詰まり")
    each = "・".join(f"{len(table_rows(r, '詰まった箇所'))}件" for r in runs)
    cut = [l for l in table_rows(merged, "削る候補") if "なし" not in l]
    print(f"書き出した: {out}（直す詰まり {len(fix)} 件／削る候補 {len(cut)} 件／各回の詰まり {each}）")


if __name__ == "__main__":
    main()
