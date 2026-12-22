#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""最小限の説明だけを、Google の「AI による概要」の定義文に近い型で作り直す（2026-12-22）。

使い方:
  python3 min_desc.py 記事.md [--term 用語名] [--write]
    --term  出典台帳 research/{用語}_claims.md を探す名前（省略時は記事の1行目の見出し）
    --write 記事の「## 最小限の説明」と frontmatter の excerpt を書き換える（省略時は表示だけ）

見本は用語DBの「Google見本」シート（2026-12-21〜22 取得）から、
UX TIMES 自身を出典にしていた3語（努力ヒューリスティック・恒常的注意力分散・バイソシエーション）を除いて使う。
作る対象と同じ用語の見本は渡さない（答えの丸写しを防ぐ）。
"""
import argparse, re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

# (用語, Google の定義文。用語名と「〜とは、」は除いた中身)
EXAMPLES = [
    ("ヒューマン・アウト・オブ・ザ・ループ", "人間が一切介入せず、AIやシステムが自律的に判断から実行までを完結させる仕組み"),
    ("AI Evals", "生成AIやAIエージェントに決まった問題を解かせ、その出力や結果を基準に沿って採点・記録することで、本番業務に任せられる品質か・変更で良くなったかを客観的に測る評価の仕組み"),
    ("ヤーキズ＝ドッドソンの法則", "人間のパフォーマンスは、適度な緊張やストレスがあるときに最も高くなるという心理学の法則"),
    ("マタイ効果", "初期の優位性や成果がさらなる機会・資源・評価を呼び込み、格差が累積的に拡大していく現象"),
    ("間欠強化", "ある行動に対して毎回ではなく、ときどき・不規則に報酬を与えることで、その行動が定着し、やめにくくなる仕組み"),
    ("人工的希少性", "十分に供給・複製できる商品やサービスに対して、法律、制度、企業の戦略によって意図的に供給量やアクセスを制限し、希少な状態を作り出すこと"),
    ("How Might We", "課題や困りごとを「どうすれば私たちは〜できるだろうか？」という前向きな問いに言い換えて、アイデア出しの出発点をつくるフレームワーク"),
    ("シグニファイア", "モノや画面を見て、ここで何をすればいいか・どう操作すればいいかを人に気づかせる行動の手掛かり"),
    ("オントロジー", "ある分野の概念とその属性・関係・ルールを、人間とコンピュータが同じ意味で扱えるように明示的に定義した意味の設計図"),
    ("コンテキストアウェアネス", "人やモノ、環境が置かれている状況をコンピュータが自動で認識し、それに合わせて最適な情報提供や制御を行う技術"),
    ("ヒューマン・イン・ザ・ループ", "AIや自動化システムの処理の流れの中に、人間の判断・確認・修正を意図的に組み込む設計の考え方"),
    ("FDE", "顧客の業務現場に直接入り込み、課題の発見からAI・システムの実装、現場への定着までを一気通貫で担うエンジニア職"),
    ("System of Engagement", "顧客や従業員、取引先など、企業と関わる人々とのつながりを築き強めることを目的としたITシステム群"),
    ("LLM-as-a-Judge", "AIが生成した回答や文章の品質を、評価基準を与えた別のAIに採点・判定させる手法"),
]

PROMPT = """UX用語集の記事の「最小限の説明」を1つだけ書いてください。

最小限の説明は、検索した人が最初に読む1文です。Google の「AI による概要」が最初に示す定義文と同じ型で書きます。

型
- 「（何が／何を）＋（どうする）＋（その結果・目的）」のあとに、上位の分類を表す名詞を置いて締める。
- 締めの名詞は、その分野で使われる呼び方にする（例：仕組み、手法、現象、法則、認知バイアス、状態、エンジニア職、フレームワーク）。
- 読者が場面を思い浮かべられる言葉を1つ入れてよい（例：「モノや画面を見て」）。
- 結果や目的は、読者の言葉で言う（例：「持続させる」より「やめにくくなる」）。
- 用語名、「〜とは」、提唱者、年、名前の由来は入れない。
- 句点を付けず、名詞で終える。1文にする。
- 長さは30〜60字を目安にする。

中身
- 下の記事本文と出典台帳に書いてあることだけを使う。記事の定義と範囲（成り立つ条件・限定語）を変えない。
- 記事の言葉が専門的すぎるときは、同じ意味の平易な言葉に言い換えてよい。

見本（Google の AI による概要の定義文。用語名は外してある）
{examples}

用語：{term}

記事本文
{article}

出典台帳
{claims}

出力は最小限の説明の1文だけにしてください。前置き・引用符・説明は付けないでください。"""


def claude(prompt):
    r = subprocess.run(["claude", "-p", "--output-format", "text", "--tools", ""], input=prompt,
                       capture_output=True, text=True, cwd="/tmp", timeout=600)
    if r.returncode != 0:
        sys.exit("claude -p 失敗: " + r.stderr[-2000:] + r.stdout[-2000:])
    return r.stdout.strip().splitlines()[-1].strip().strip("「」\"'").rstrip("。")


def norm(s):
    return re.sub(r"[\s・＝=\-‐]", "", s).lower()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("article")
    ap.add_argument("--term")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    path = Path(a.article)
    text = path.read_text()
    body = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)
    m = re.search(r"^#\s+(.+)$", body, flags=re.M)
    term = a.term or (m.group(1).strip() if m else path.stem)
    cp = REPO / f"research/{term}_claims.md"
    claims = cp.read_text() if cp.exists() else "（台帳なし。記事本文だけを使う）"
    ex = "\n".join(f"- {t}：{d}" for t, d in EXAMPLES if norm(t) not in norm(term) and norm(term) not in norm(t))
    new = claude(PROMPT.format(examples=ex, term=term, article=body, claims=claims))
    om = re.search(r"## 最小限の説明\n+(.+)", text)
    old = om.group(1).strip() if om else "（なし）"
    print(f"用語　：{term}\n今　　：{old}（{len(old)}字）\n新　　：{new}（{len(new)}字）")
    if a.write and om:
        text = text[:om.start(1)] + new + text[om.end(1):]
        text = re.sub(r'^(excerpt:\s*)".*?"', lambda x: f'{x.group(1)}"{new}"', text, count=1, flags=re.M)
        path.write_text(text)
        print("書き換えた:", path)


if __name__ == "__main__":
    main()
