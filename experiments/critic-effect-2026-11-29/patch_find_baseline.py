"""collect_edit_gaps.py の find_baseline を直す（2026-11-29）。
1. 用語DBの用語名の末尾にある括弧つき英語名を外しても探す（低位安定（Low-Level Stability）→ 低位安定）
2. 版が複数あるときは、用語DBの生成バージョン（S列）と同じ版を選ぶ（v25 より v3 を拾う取り違えを防ぐ）
"""
import sys
from pathlib import Path
p = Path('scripts/collect_edit_gaps.py')
t = p.read_text()
OLD = '''def find_baseline(term):
    hits = sorted((BASE / "drafts" / "_baseline").glob(f"{term}_*.md"))
    if hits:
        return hits[-1], "baseline"
    p = BASE / "drafts" / f"{term}.md"
    return (p, "drafts") if p.exists() else (None, None)
'''
NEW = '''def term_keys(term):
    """用語DBの名前と、末尾の括弧つき英語名を外した名前の両方で探す。"""
    keys = [term]
    bare = re.sub(r"\\s*[（(][^（）()]*[）)]\\s*$", "", term).strip()
    if bare and bare != term:
        keys.append(bare)
    return keys


def version_key(path, key):
    m = re.match(rf"{re.escape(key)}_v(\\d+)", path.name)
    return (int(m.group(1)) if m else -1, path.stat().st_mtime)


def find_baseline(term, version=""):
    for key in term_keys(term):
        hits = list((BASE / "drafts" / "_baseline").glob(f"{key}_*.md"))
        if hits:
            if version:
                exact = BASE / "drafts" / "_baseline" / f"{key}_{version}.md"
                if exact.exists():
                    return exact, "baseline"
                same = [h for h in hits if re.match(rf"{re.escape(key)}_{re.escape(version)}(?![0-9])", h.name)]
                if same:
                    return max(same, key=lambda h: h.stat().st_mtime), "baseline"
            return max(hits, key=lambda h: version_key(h, key)), "baseline"
    for key in term_keys(term):
        p = BASE / "drafts" / f"{key}.md"
        if p.exists():
            return p, "drafts"
    return None, None
'''
CALL_OLD = 'src_path, src_label = find_baseline(term)'
CALL_NEW = 'src_path, src_label = find_baseline(term, version)'
if t.count(OLD) != 1 or t.count(CALL_OLD) != 1:
    sys.exit('止めた: 旧コードが見つからない')
p.write_text(t.replace(OLD, NEW).replace(CALL_OLD, CALL_NEW))
print('書き換えた:', p)
