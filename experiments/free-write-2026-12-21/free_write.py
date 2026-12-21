#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""書き手の禁止事項を外し、記事の構成と読み手役の指摘だけで書かせる実験（2026-12-21）。

書き手（claude -p）に渡すのは、用語名・構成（見出しの並び）・出典台帳（材料として）だけ。
P1〜P8・F1〜F6・字数上限は渡さない。台帳の外を書くことも禁じない。
その後 novice_read.py（2回読み＋突き合わせ）で詰まりと削る候補を出し、書き手に自由に直させる。
止める条件は v34 と同じ（直す詰まり0件か前周から減らない、最大4周）。字数上限は置かない。
"""
import re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
TERM = "ヒューマン・アウト・オブ・ザ・ループ"
CLAIMS = (REPO / f"research/{TERM}_claims.md").read_text()

STRUCTURE = """## {用語名}
## 最小限の説明
（1行の短い説明）
-- wp分割ライン--
（見出しなしのリード文）
## {定義や本質を表す見出し}
## 語源・提唱者
## {効果や現れ方を表す見出し}
## {実務でどう使われるかを表す見出し}
## 関連用語
 - （用語）"""

FIRST = f"""UX用語集の記事「{TERM}」を書いてください。
読者はAIや統計の前提知識がない人です。読み手が分かることだけを考えて、自由に書いてください。
守るのは次の見出しの並びだけです。文体・長さ・書いてよい内容に制限はありません。

{STRUCTURE}

材料として調べた出典台帳を渡します。使い方は自由です。

{CLAIMS}

記事のMarkdownだけを出力してください（前置き・説明は不要）。"""

REVISE = """次の記事を、前提知識のない読み手が読んで出た指摘をもとに書き直してください。
読み手が分かることだけを考えて、自由に直してください。守るのは見出しの並びだけです。
書き足し・削除・言い換え・構成の中の順番の入れ替え、どれも自由です。

# 読み手の指摘
{notes}

# 今の記事
{article}

書き直した記事のMarkdownだけを出力してください（前置き・説明は不要）。"""


def claude(prompt):
    r = subprocess.run(["claude", "-p", "--output-format", "text", "--tools", ""], input=prompt,
                       capture_output=True, text=True, cwd="/tmp", timeout=1800)
    if r.returncode != 0:
        sys.exit("claude -p 失敗: " + r.stderr[-2000:] + r.stdout[-2000:])
    return re.sub(r"^```(?:markdown|md)?\n|\n```\s*$", "", r.stdout.strip())


def body_chars(md):
    md = md.split("-- wp分割ライン--", 1)[-1]
    md = re.split(r"^## 関連用語", md, flags=re.M)[0]
    return len(re.sub(r"\s|^#+.*$", "", md, flags=re.M))


def read(path, n):
    out = OUT / f"novice_r{n}.md"
    r = subprocess.run([sys.executable, str(REPO / "scripts/novice_read.py"), str(path), "--out", str(out)],
                       capture_output=True, text=True, cwd=REPO)
    print(r.stdout.strip(), r.stderr[-500:], flush=True)
    m = re.search(r"直す詰まり (\d+) 件", r.stdout)
    return int(m.group(1)), out.read_text()


def notes_of(text):
    keep = []
    for h in ["## 直す詰まり", "## 削る候補"]:
        m = re.search(re.escape(h) + r".*?(?=\n## |\Z)", text, flags=re.S)
        if m:
            keep.append(m.group(0))
    return "\n\n".join(keep)


def main():
    # 再開: python3 free_write.py 開始周 前周の直す詰まり件数
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    prev = int(sys.argv[2]) if len(sys.argv) > 2 else None
    path = OUT / f"free_r{start}.md"
    if start == 0:
        art = claude(FIRST)
        path.write_text(art)
        print(f"r0 本文 {body_chars(art)}字", flush=True)
    for n in range(start, 5):
        cnt, text = read(path, n)
        print(f"r{n} 直す詰まり {cnt} 件 / 本文 {body_chars(path.read_text())}字", flush=True)
        if cnt == 0 or (prev is not None and cnt >= prev) or n == 4:
            print(f"停止: r{n}", flush=True)
            break
        prev = cnt
        art = claude(REVISE.format(notes=notes_of(text), article=path.read_text()))
        path = OUT / f"free_r{n+1}.md"
        path.write_text(art)


if __name__ == "__main__":
    main()
