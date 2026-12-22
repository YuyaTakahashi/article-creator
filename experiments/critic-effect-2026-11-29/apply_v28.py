"""v28：言い換えの厳格モードを外す（prune #2・6記事の証拠）。旧文が1回だけ見つからなければ止まる。"""
import sys, shutil
from pathlib import Path

S = '日常で目にする語（アイコン・マウス・データベース・アカウント・アプリなど）と、記事の主題に含まれる語は言い換えない。'
edits = [
    (Path('prompts/01_information_gathering.md'),
     '分野固有の専門用語は、知らない読者を想定して実際に起きていることに言い換える。',
     '分野固有の専門用語は、知らない読者を想定して実際に起きていることに言い換える。' + S),
    (Path('prompts/02_polishing.md'),
     '分野固有の専門語は、実際に起きていることに言い換える。',
     '分野固有の専門語は、実際に起きていることに言い換える。' + S),
    (Path('scripts/gpt_write.py'),
     '英字の略語も初めて出る箇所で日本語に開く。',
     '英字の略語も初めて出る箇所で日本語に開く。' + S),
    (Path('.agent/skills/article-critic/references/reader-critic.md'),
     '`difficulty + it` が0.7以下の記事では特に厳しく見る。',
     '日常で目にする語（アイコン・マウス・データベース・アカウント・アプリなど）と、記事の主題に含まれる語は数えず、言い換えを求めない。'),
]
out = {}
for p, old, new in edits:
    t = out.get(p, p.read_text())
    if t.count(old) != 1:
        sys.exit(f'止めた: {p} の旧文が {t.count(old)} 回')
    out[p] = t.replace(old, new)
for p, t in out.items():
    p.write_text(t); print('書き換えた:', p)
shutil.copy('.agent/skills/article-critic/references/reader-critic.md', 'cowork-skills/article-critic/references/reader-critic.md')
print('cowork-skills を同期した')
