#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""（step4: step3＋直すときに新しい概念を持ち込まない、を足した版）書き手の禁止事項を外し、記事の構成と読み手役の指摘だけで書かせる実験（2026-12-21）。

書き手（claude -p）に渡すのは、用語名・構成（見出しの並び）・出典台帳（材料として）だけ。
P1〜P8・F1〜F6・字数上限は渡さない。台帳の外を書くことも禁じない。
その後 novice_read.py（2回読み＋突き合わせ）で詰まりと削る候補を出し、書き手に自由に直させる。
止める条件は v34 と同じ（直す詰まり0件か前周から減らない、最大4周）。字数上限は置かない。
"""
import os, re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = Path(os.environ.get("FW_OUT") or Path(__file__).resolve().parent / "step4")
TERM = os.environ.get("FW_TERM", "ヒューマン・アウト・オブ・ザ・ループ")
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

RULES = """守ること（読みやすさのルール）
1. 例は1本にする。記事全体で同じ1つの場面を使い回し、別の例を足さない。
2. 同じことを二度言わない。前の節で言ったことを言い直さない。
3. 誤解を先回りして打ち消す文（「〜という意味ではない」）を置かない。誤解されそうな文は、打ち消しを足さずにその文を言い換える。
4. 記事の外の話をしない。「この記事では〜」「〜を読んで書いた」のような書き手の事情や、「筆者は〜と考える」のような意見を書かない。
5. 本文（リード文から関連用語の手前まで）は{limit}字以内にする。
6. 文末は「である調」にする。
7. 記事タイトルは日本語だけにし、英語名を併記しない。
8. 最小限の説明は30〜60字で、句点を付けず、名詞で締める（「〜という状態」「〜する仕組み」など）。
9. 2つ以上のものを同じ観点で比べるときは表にし、3つ以上の並び・手順・条件の分解は箇条書きにする。ただし表や箇条書きに載せる中身は、先に本文の文章で説明する。表は文章の要約として置き、表を消しても本文だけで意味が通じるようにする。表の直前に「次の表のようになる」のような前置きの文は置かない。表のセルは短い語句にする。
10. 見出しは、読者がその節で何が分かるかを一目でつかめる言葉にする。
11. リード文は、用語の定義を1文で言い切ってから、通し例を出す。読者が知らない語の説明が定義より先に要るときだけ、定義の前に1〜2文置く。
12. 最後の内容セクションの終わりに、記事全体の要点を2〜3文で言い直す（見出しは付けない）。これは2の例外とする。
13. 「語源・提唱者」の見出しは変えない。この節には、台帳にある範囲で ①提唱当時、誰が・どんな場面で何に困っていたか ②何を確かめる／解くために示したか ③その結果何が変わったか を書く。人物・企業・製品の名前には、初出で何者かを一言添える。"""

FIRST = f"""UX用語集の記事「{TERM}」を書いてください。
読者はAIや統計の前提知識がない人です。読み手が分かることだけを考えて、自由に書いてください。
守るのは次の見出しの並びと、その下のルールだけです。それ以外の書き方は自由です。

{STRUCTURE}

{RULES.format(limit=2500)}

材料として調べた出典台帳を渡します。使い方は自由です。

{CLAIMS}

記事のMarkdownだけを出力してください（前置き・説明は不要）。"""

REVISE = """次の記事を、前提知識のない読み手が読んで出た指摘をもとに書き直してください。
読み手が分かることだけを考えて直してください。守るのは見出しの並びと、下のルールだけです。
直し方の順番：まず詰まった元の文を言い換えるか削る。それでも答えが要るときだけ1文を足す。
詰まった文が、用語の使い方を変えない脇の話なら、答えずに文ごと削る。
直すときに、記事にまだ出ていない新しい概念（新しい用語・区分・表）を持ち込まない。
ただし「語源・提唱者」の節で ①〜③（ルール13）を運ぶ文は、削る候補に挙がっても削らない。詰まりがあれば言い換えるか、何者かを一言添えて直す。
「削る候補」に挙がった文は削る。

{rules}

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
    limit = int(body_chars((OUT / "free_r0.md").read_text()) * 1.1)
    print(f"字数上限 {limit}字（初稿の1.1倍）", flush=True)
    for n in range(start, 5):
        cnt, text = read(path, n)
        print(f"r{n} 直す詰まり {cnt} 件 / 本文 {body_chars(path.read_text())}字", flush=True)
        if cnt == 0 or (prev is not None and cnt >= prev) or n == 4:
            print(f"停止: r{n}", flush=True)
            break
        prev = cnt
        art = claude(REVISE.format(notes=notes_of(text), article=path.read_text(), rules=RULES.format(limit=limit)))
        path = OUT / f"free_r{n+1}.md"
        path.write_text(art)


if __name__ == "__main__":
    main()
