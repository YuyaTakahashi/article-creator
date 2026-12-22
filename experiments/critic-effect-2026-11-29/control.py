"""対照：関門が触らなかった文（T3とBの両方にある文）は、公開版にどれだけ残ったか。
関門が足した文の残存率と比べ、人が関門の手を特に嫌ったかを見る。"""
import json, re, sys
sys.path.insert(0, 'experiments/critic-effect-2026-11-29'); sys.path.insert(0, 'scripts')
import run as R
import collect_edit_gaps as g
env = g.load_env(); rows = g.read_sheet()
wp = {str(r[1]).strip(): str(r[16]).strip() for r in rows[1:] if len(r) > 16 and str(r[16]).strip()}
res = json.load(open('experiments/critic-effect-2026-11-29/results.json'))
tot = dict(same=0, same_kept=0, new=0, new_kept=0)
for c in res:
    t = c['term']
    if c['new_kept'] + c['new_lost'] == 0: continue
    t3p = sorted((g.BASE/'pipeline'/'gpt').glob(f'{t}_turn3_*.md'))[-1]
    bp = g.BASE/'drafts'/'_baseline'/c['base']
    T3 = R.sents(g.md_paragraphs(R.cut_related(t3p.read_text())))
    B = R.sents(g.md_paragraphs(R.cut_related(bp.read_text())))
    html = re.split(r'<h2[^>]*>\s*関連用語', g.fetch_wp(env, wp[t])[0])[0]
    P = R.sents(g.html_paragraphs(html))
    same = [s for s in B if s in set(T3)]
    kept = sum(1 for s in same if R.best(s, P)[0] >= R.TH)
    n = c['new_kept'] + c['new_lost']
    print(f"{t}\t触らない文 {kept}/{len(same)}={kept/len(same):.0%}\t関門が足した文 {c['new_kept']}/{n}={c['new_kept']/n:.0%}")
    tot['same'] += len(same); tot['same_kept'] += kept; tot['new'] += n; tot['new_kept'] += c['new_kept']
print(f"合計\t触らない文 {tot['same_kept']}/{tot['same']}={tot['same_kept']/tot['same']:.0%}\t関門が足した文 {tot['new_kept']}/{tot['new']}={tot['new_kept']/tot['new']:.0%}")
