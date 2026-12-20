#!/usr/bin/env python3
"""出典台帳の引用が、取得した原文テキストに実在するかを照合する。

使い方: python3 check_quotes.py ledger.md sources_dir url_map.tsv
出力: 行ごとに OK / NG / NOSRC / CALC と、NG の引用片
"""
import re, sys, unicodedata, pathlib

def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.lower()
    # 空白・改行・ハイフン・引用符の揺れを吸収する
    return re.sub(r"[\s\-‐-―\"'`]+", "", s)

def load_map(path):
    m = []
    for line in pathlib.Path(path).read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        key, fname = line.split("\t")
        m.append((key, fname))
    return m

def main():
    ledger, srcdir, mapfile = sys.argv[1:4]
    umap = load_map(mapfile)
    cache = {}
    results = []
    for line in pathlib.Path(ledger).read_text().splitlines():
        m = re.match(r"^(C\d+)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*)$", line)
        if not m:
            continue
        cid, fact, url, quote = m.groups()
        if "計算" in url:
            results.append((cid, "CALC", ""))
            continue
        fname = next((f for k, f in umap if k in url), None)
        files = [f for f in (fname or "").split(",") if f and (pathlib.Path(srcdir) / f).exists()]
        if not files:
            results.append((cid, "NOSRC", url))
            continue
        if fname not in cache:
            cache[fname] = "".join(norm((pathlib.Path(srcdir) / f).read_text(errors="ignore")) for f in files)
        text = cache[fname]
        frags = re.findall(r'"([^"]{8,})"', quote) or re.findall(r"「([^」]{8,})」", quote) or re.findall(r"“([^”]{8,})”", quote)
        if not frags:
            results.append((cid, "NOQUOTE", quote[:60]))
            continue
        bad = []
        for fr in frags:
            # 引用内の省略記号（...）は区切りとして扱う
            parts = [p for p in re.split(r"\.\.\.|…", fr) if len(norm(p)) >= 6]
            for p in parts:
                if norm(p) not in text:
                    bad.append(p.strip()[:90])
        results.append((cid, "NG" if bad else "OK", " / ".join(bad)))
    counts = {}
    for cid, st, info in results:
        counts[st] = counts.get(st, 0) + 1
        if st != "OK":
            print(f"{cid}\t{st}\t{info}")
    print("---")
    print("\t".join(f"{k}={v}" for k, v in sorted(counts.items())))

if __name__ == "__main__":
    main()
