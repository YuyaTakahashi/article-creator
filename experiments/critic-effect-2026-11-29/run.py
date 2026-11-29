"""書いたあとの関門（Critic の往復＋Step 6 照合）は、記事を人の好みに近づけているか。
T3 = GPT turn3（関門の前） / B = drafts/_baseline（関門の後・人の前） / P = WP公開版（人の後）
関門が動かした文を、人が残したか・戻したかで数える。生成は一切しない。
"""
import json, re, sys, difflib
from pathlib import Path
sys.path.insert(0, 'scripts')
import collect_edit_gaps as g

OUT = Path('experiments/critic-effect-2026-11-29')
TH = 0.8

def sents(paras):
    out = []
    for p in paras:
        for s in re.split(r'(?<=[。！？])', p):
            s = s.strip()
            if len(s) >= 8:
                out.append(s)
    return out

def cut_related(md):
    return re.split(r'^##\s*関連用語', md, flags=re.M)[0]

def best(s, pool):
    if not pool:
        return 0.0, ''
    r = [(difflib.SequenceMatcher(None, s, x, autojunk=False).ratio(), x) for x in pool]
    return max(r)

def pick_baseline(term, t3_mtime):
    hits = sorted((g.BASE / 'drafts' / '_baseline').glob(f'{term}_*.md'), key=lambda p: p.stat().st_mtime)
    after = [h for h in hits if h.stat().st_mtime >= t3_mtime]
    return after[0] if after else None

def main():
    env = g.load_env()
    rows = g.read_sheet()
    wp = {str(r[1]).strip(): str(r[16]).strip() for r in rows[1:] if len(r) > 16 and str(r[16]).strip()}
    terms = sorted({p.name.split('_turn3_')[0] for p in (g.BASE / 'pipeline' / 'gpt').glob('*_turn3_*.md')})
    res, detail = [], []
    for t in terms:
        t3p = sorted((g.BASE / 'pipeline' / 'gpt').glob(f'{t}_turn3_*.md'))[-1]
        bp = pick_baseline(t, t3p.stat().st_mtime)
        if not bp or t not in wp:
            print(f'{t}: 飛ばす（baseline={bp} wp={t in wp}）'); continue
        T3 = sents(g.md_paragraphs(cut_related(t3p.read_text())))
        B = sents(g.md_paragraphs(cut_related(bp.read_text())))
        html, link, mod = g.fetch_wp(env, wp[t])
        html = re.split(r'<h2[^>]*>\s*関連用語', html)[0]
        P = sents(g.html_paragraphs(html))
        c = dict(term=t, base=bp.name, T3=len(T3), B=len(B), P=len(P),
                 new_kept=0, new_lost=0, del_restored=0, del_stayed=0,
                 edit_toB=0, edit_toT3=0, edit_neither=0,
                 len_T3=sum(map(len, T3)), len_B=sum(map(len, B)), len_P=sum(map(len, P)))
        sT3, sB = set(T3), set(B)
        for s in B:
            if s in sT3: continue
            rt, src = best(s, T3)
            rp, _ = best(s, P)
            if rt < TH:   # 関門が足した文
                k = 'new_kept' if rp >= TH else 'new_lost'; c[k] += 1
                detail.append((t, k, s, ''))
            else:         # 関門が小さく書き換えた文：公開版はどちらに近いか
                rsrc, _ = best(src, P)
                k = 'edit_toB' if rp > rsrc and rp >= 0.6 else ('edit_toT3' if rsrc > rp and rsrc >= 0.6 else 'edit_neither')
                c[k] += 1; detail.append((t, k, s, src))
        for s in T3:
            if s in sB: continue
            rb, _ = best(s, B)
            if rb >= TH: continue
            rp, _ = best(s, P)
            k = 'del_restored' if rp >= TH else 'del_stayed'; c[k] += 1
            detail.append((t, k, s, ''))
        res.append(c); print(json.dumps(c, ensure_ascii=False), flush=True)
    (OUT / 'results.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
    with open(OUT / 'detail.tsv', 'w') as f:
        for d in detail: f.write('\t'.join(d) + '\n')

if __name__ == '__main__':
    main()
