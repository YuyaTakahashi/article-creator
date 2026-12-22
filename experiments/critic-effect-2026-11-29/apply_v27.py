"""v27 改訂（proposal-2026-11-29-v27.md）を当てる。旧文が1回だけ見つからなければ何も書かずに止まる。"""
import sys
from pathlib import Path

P02 = Path('prompts/02_polishing.md')
SC = [Path('.agent/skills/article-critic/references/style-critic.md'),
      Path('cowork-skills/article-critic/references/style-critic.md')]

HEAD_OLD = "- 見出しは15文字程度で、「特徴」「メリット」「手順」のような定型を使わない。読者が直感的に分かる口語・状態表現で書く（NG: `手間の量が品質の代わりになる` / OK: `苦労した分だけ、良く見える`）。主語を省くのは、見出し単体で何の話かが一意に決まるときだけにする。「〜ではない」という否定形の見出しにしない。見出しも P1 に従い、仮説を事実として言い切らない。"
HEAD_NEW = "- 見出しは、読者がその節で何が分かるかを一目でつかめる言葉にする。「〜の違い」「〜のメリット」「なぜ〜のか」のような定型や問いの形を使ってよい。見出しも P1 に従い、仮説を事実として言い切らない。"

DEF_START = "- 定義文の型は、用語の種類で選ぶ。\n"
DEF_END = "（何を入れれば求まるかを先に出す）\n"
DEF_NEW = "- 定義文は1文で短く言い切る。道具・手法・概念は目的か役割で（例: `ファインマン・テクニックとは、「理解したつもり」を見つけるための学習法である`）、現象・効果・バイアスは場面と起きることで、指標・計算は何から何を求めるかで書く。手順・仕組み・補足は定義文に積まず、次の文に回す。条件の核は、定義文かその直後の1文に入れる。\n"

EMO_OLD = "- 「〜してしまう」など、書き手の評価や情緒を入れない。\n"

SUBJ_NEW = """### 3. 主語が2通りに読める文の不在

主語が省かれているせいで、誰がしたのかが2通り以上に読める文がないか。文脈から主語が一意に決まる文は数えず、主語を足す直しは出さない。同じ主語（「利用者は」「開発者は」など）を2文以上続けて書いている箇所は、1か所として数える。

- 3点：0か所
- 2点：1〜2か所
- 1点：3か所以上

"""

def once(text, old, label):
    n = text.count(old)
    if n != 1:
        sys.exit(f'止めた: {label} の旧文が {n} 回見つかった')

t = P02.read_text()
once(t, HEAD_OLD, '見出し'); t = t.replace(HEAD_OLD, HEAD_NEW)
once(t, DEF_START, '定義文の型（始まり）')
i = t.index(DEF_START); j = t.index(DEF_END, i) + len(DEF_END)
if t[i:j].count('\n') != 4:
    sys.exit('止めた: 定義文の型の範囲が4行でない')
t = t[:i] + DEF_NEW + t[j:]
once(t, EMO_OLD, '情緒表現'); t = t.replace(EMO_OLD, '')
if t.count('（15文字程度）}') != 3:
    sys.exit('止めた: 見出し枠の（15文字程度）が3か所でない')
t = t.replace('（15文字程度）}', '}')
out = {P02: t}

for p in SC:
    s = p.read_text()
    a = s.index('### 3. 主語の明示'); b = s.index('### 4.', a)
    out[p] = s[:a] + SUBJ_NEW + s[b:]

for p, s in out.items():
    p.write_text(s)
    print('書き換えた:', p)
