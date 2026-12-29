#!/usr/bin/env python3
"""生成済みの記事MDを用語DBに反映する（Doc化のあとの最後の一手）。

article-creator は drafts/*.md を作るところまでで終わる。そこから先の
「用語DBのどの行か探して、ステータス・Docリンク・メタデータ・レシピ版を書き戻す」を
このスクリプトが引き受ける。フロントマターを読むので、値を手で写す必要はない。

Cowork のサンドボックスからは GAS の webhook に届かない（外部HTTPSが403）。
Cowork で使うときは Desktop Commander 経由でこのスクリプトを実行する。
Doc化そのものは Drive コネクタ（create_file）が担当し、ここでは受け取った URL を書き戻すだけ。

使い方:
    python3 scripts/register_draft.py drafts/モーダル.md --doc-url "https://docs.google.com/..."
    python3 scripts/register_draft.py drafts/OOUX.md --doc-url "..." \
        --regenerated-from v0 --old-doc-url "https://docs.google.com/...旧..."
    python3 scripts/register_draft.py drafts/モーダル.md --doc-url "..." --dry-run
    python3 scripts/register_draft.py drafts/ヘーゲルの弁証法.md --portrait-only --id G-087
        肖像（X列）だけを書き戻す。Docに肖像を入れていた頃に作った記事の後追い用

用語DBの行は、ファイル名（drafts/{用語}.md）を用語名として B列 から探す。
見つからなければ add_term で新しい行を作ってから書き戻す。--term で明示もできる。
"""

import argparse
import json
import os
import re
import subprocess
import sys
import unicodedata
import urllib.request
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))
from portraits import portraits_json  # noqa: E402


def refresh_portraits(path, dry_run=False, skip=False):
    """書き戻す前に、語源・提唱者の人物の肖像を Wikipedia から取って下書きに入れ、本文を返す。
    肖像を取る工程がどこにも無く、X列が空のまま登録され続けていたため、書き戻しの入口で必ず通す"""
    text = path.read_text(encoding="utf-8")
    if skip:
        return text
    try:
        from fetch_portraits import ensure_portraits
        new, report = ensure_portraits(text)
    except Exception as e:  # 肖像が取れなくても書き戻しは止めない
        print(f"  [肖像] 取得を飛ばした（{e}）", file=sys.stderr)
        return text
    for line in report:
        print("  [肖像] " + line)
    if new != text and not dry_run:
        path.write_text(new, encoding="utf-8")
    return new
SHEET_ID = "1GEhserUiXQIHG8xNl2jUdLvrD2fHzeWXGkdJ_sZGCgY"
TAB = "UX TIMES 用語DB"
# 行数は固定せず広めに読む。上限を切ると、超えた行の用語が「無い」と判定されて重複行が生える。
READ_RANGE = f"'{TAB}'!A1:V1000"
PUBLISHED = "公開済み"


def load_env():
    env = {}
    p = BASE / ".env"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    for k in ("GAS_WEBAPP_URL", "GAS_TOKEN"):
        if os.environ.get(k):
            env[k] = os.environ[k]
    return env


def read_frontmatter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        sys.exit(f"フロントマターが無い: {path}")
    lines = text.split("\n")
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        sys.exit(f"フロントマターが閉じていない: {path}")
    fm = {}
    for line in lines[1:end]:
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*:\s*(.*)$", line)
        if m:
            fm[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return fm


def read_sheet():
    out = subprocess.run(
        ["gws", "sheets", "+read", "--spreadsheet", SHEET_ID, "--range", READ_RANGE, "--format", "json"],
        capture_output=True, text=True)
    body = out.stdout[out.stdout.find("{"):] if "{" in out.stdout else ""
    if not body:
        sys.exit(f"用語DBを読めなかった: {out.stderr.strip()[:200]}")
    return json.loads(body).get("values", [])


def norm(s):
    s = unicodedata.normalize("NFKC", str(s))
    return re.sub(r"[\s　・（）()/]", "", s).lower()


def find_row(rows, term):
    """B列から用語を探す。表記ゆれ（全角半角・中黒・カッコ）は吸収する。"""
    for i, r in enumerate(rows[1:], start=2):
        if len(r) > 1 and str(r[1]).strip() == term:
            return i, str(r[0]).strip(), r
    for i, r in enumerate(rows[1:], start=2):
        if len(r) > 1 and norm(r[1]) == norm(term):
            return i, str(r[0]).strip(), r
    # B列に「勾配消失・勾配爆発（Vanishing Gradient / Exploding Gradient）」のように
    # 英語名を括弧で添えた行は、末尾の括弧書きを外して照合する。
    # 外さないと、ファイル名（日本語名のみ）と一致せず、同じ用語の行が新しく生える。
    for i, r in enumerate(rows[1:], start=2):
        if len(r) > 1 and norm(strip_paren(r[1])) == norm(strip_paren(term)):
            return i, str(r[0]).strip(), r
    return None, None, None


def strip_paren(s):
    """末尾の括弧書き（全角・半角）を外す。「FDE（Forward Deployed Engineer）」→「FDE」"""
    return re.sub(r"\s*[（(][^（）()]*[）)]\s*$", "", unicodedata.normalize("NFKC", str(s)).strip())


def post(env, payload, dry_run=False):
    payload = dict(payload, token=env["GAS_TOKEN"])
    if dry_run:
        shown = dict(payload, token="***")
        print("  [dry-run] POST " + json.dumps(shown, ensure_ascii=False)[:500])
        return {"ok": True, "dry_run": True}
    req = urllib.request.Request(env["GAS_WEBAPP_URL"],
                                 data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=90).read().decode("utf-8"))


def save_baseline(md_path, term, version):
    """Doc化した時点の本文を控える。

    これが「AIの初稿」の正本になる。以降は人がDoc・WordPress側を直すので、
    公開後にこの控えと突き合わせれば「人が何を直したか」が分かる。
    drafts/ のMDは article-review の再実行や作り直しで上書きされうるため、別に残す。
    """
    d = BASE / "drafts" / "_baseline"
    d.mkdir(parents=True, exist_ok=True)
    dest = d / f"{term}_{version}.md"
    if dest.exists():
        return None
    dest.write_text(md_path.read_text(encoding="utf-8"), encoding="utf-8")
    return dest.relative_to(BASE)


def warn_if_gates_skipped(path):
    """関門（scripts/check_gates.py）を今の本文で通していなければ警告する。

    Step 9.7 で必ず通す取り決めだが、LLM が黙って飛ばしても記事は出来てしまう。
    結果に残した本文の指紋と今の本文を比べ、通していない・通したあとに直した・不合格のまま、を知らせる。
    """
    from check_gates import content_hash
    p = BASE / "pipeline/gates" / f"{path.stem}.json"
    if not p.exists():
        msg = "関門を通した記録が無い"
    else:
        r = json.loads(p.read_text(encoding="utf-8"))
        if r["hash"] != content_hash(path.read_text(encoding="utf-8")):
            msg = "関門を通したあとに本文が変わっている"
        elif not r["pass"]:
            msg = f"必須の項目が不合格のまま（{'・'.join(r['failed'])}）"
        else:
            return
    print(f'警告: {msg}。確かめる: python3 scripts/check_gates.py "drafts/{path.name}"', file=sys.stderr)


def main():
    ap = argparse.ArgumentParser(description="記事MDを用語DBに反映する")
    ap.add_argument("md", help="drafts/{用語}.md")
    ap.add_argument("--doc-url", help="Doc化で作ったGoogleドキュメントのURL（--portrait-only 以外では必須）")
    ap.add_argument("--no-fetch-portraits", action="store_true",
                    help="Wikipedia から肖像を取りに行かない（下書きにある <figure> だけを送る）")
    ap.add_argument("--portrait-only", action="store_true",
                    help="肖像（X列）だけを書き戻す。ステータスやDocリンクには触らない")
    ap.add_argument("--id", help="用語DBのG-ID。ファイル名と用語名が一致しないときに指定する")
    ap.add_argument("--term", help="用語DBのB列と照合する用語名（既定はファイル名）")
    ap.add_argument("--regenerated-from", help="作り直しのとき、元のレシピ版（例: v0）")
    ap.add_argument("--old-doc-url", help="作り直しのとき、前の版のDoc URL")
    ap.add_argument("--context", default="", help="新規行を作るときの補足・文脈")
    ap.add_argument("--dry-run", action="store_true", help="送信内容を出すだけで書き込まない")
    args = ap.parse_args()
    if not args.portrait_only and not args.doc_url:
        ap.error("--doc-url が必要（肖像だけを書き戻すなら --portrait-only）")

    env = load_env()
    if not args.dry_run and (not env.get("GAS_WEBAPP_URL") or not env.get("GAS_TOKEN")):
        sys.exit(".env に GAS_WEBAPP_URL / GAS_TOKEN が無い")

    path = Path(args.md)
    if not path.is_absolute():
        path = BASE / args.md
    if not path.exists():
        sys.exit(f"見つからない: {args.md}")

    if args.portrait_only:
        gid = args.id
        if not gid:
            _, gid, _ = find_row(read_sheet(), args.term or path.stem)
        if not gid:
            sys.exit(f"用語DBに行が見つからない: {args.term or path.stem}（--id G-xxx で指定する）")
        portrait = portraits_json(refresh_portraits(path, args.dry_run, args.no_fetch_portraits))
        res = post(env, {"action": "update_row", "id": gid, "portrait": portrait}, args.dry_run)
        if not res.get("ok"):
            sys.exit(f"update_row に失敗: {res}")
        print(f"完了: {gid} に肖像 {len(json.loads(portrait))} 件を書き戻した")
        return 0

    body_now = refresh_portraits(path, args.dry_run, args.no_fetch_portraits)
    fm = read_frontmatter(path)
    term = args.term or path.stem
    warn_if_gates_skipped(path)
    stamped = fm.get("creator_version", "")
    if not stamped:
        print("警告: レシピ版が刻まれていない。先に stamp_version.py を実行しておくこと", file=sys.stderr)
    elif not args.regenerated_from:
        # 生成したてなのに旧版が刻まれているのは、たいてい --backfill の当て間違い。
        # 気づかず登録すると、その記事は最初から「作り直し対象」として扱われてしまう。
        try:
            sys.path.insert(0, str(BASE / "scripts"))
            from recipe_version import state as recipe_state
            current = recipe_state()["version"]
            if stamped != current:
                print(f"警告: この記事は {stamped} と刻まれているが、いまのレシピは {current}。", file=sys.stderr)
                print(f'  いま生成した記事なら刻み直す: python3 scripts/stamp_version.py "{args.md}"',
                      file=sys.stderr)
        except Exception:
            pass

    rows = read_sheet()
    if args.id:
        hit = [(i, r) for i, r in enumerate(rows[1:], start=2) if r and str(r[0]).strip() == args.id]
        if not hit:
            sys.exit(f"用語DBに {args.id} が無い")
        row_no, row = hit[0]
        gid = args.id
    else:
        row_no, gid, row = find_row(rows, term)
    if gid:
        print(f"用語DB: {gid}（{row_no}行目）に反映する")
    elif args.regenerated_from:
        # 作り直しなら元の行が必ずあるはず。見つからないまま新しい行を足すと重複になるので止める
        sys.exit(f"用語DB: 作り直しなのに「{term}」の行が見つからない。--id G-xxx で指定する")
    else:
        print(f"用語DB: 「{term}」が見つからないので新しい行を作る")
        res = post(env, {"action": "add_term", "silent": True, "term": term,
                         "context": args.context, "proposer": "article-creator",
                         "note": "記事生成時に自動追加"}, args.dry_run)
        if not res.get("ok"):
            sys.exit(f"add_term に失敗: {res}")
        gid = res.get("id", "G-???")
        row = None
        print(f"  → {gid} を追加した")

    prev_status = str(row[7]).strip() if row and len(row) > 7 else ""

    payload = {
        "action": "update_row",
        "id": gid,
        "doc_url": args.doc_url,
        "generated_at": date.today().isoformat(),
        "slug": fm.get("slug", ""),
        "english": fm.get("english", ""),
        "excerpt": fm.get("excerpt", ""),
        "eyecatch_prompt": fm.get("eyecatch_prompt", ""),
        "creator_version": fm.get("creator_version", ""),
        "recipe_hash": fm.get("recipe_hash", ""),
        "flag": False,
        # 肖像はDocに入れず、ここでX列に控える。用語くんがWP下書きにするときに差し込む
        "portrait": portraits_json(body_now),
    }
    if fm.get("category_id"):
        payload["category_id"] = fm["category_id"]
    if fm.get("wp_post_id"):
        payload["wp_post_id"] = fm["wp_post_id"]
    if fm.get("featured_media"):
        payload["featured_media"] = fm["featured_media"]

    if args.regenerated_from:
        # 公開中の本文は旧版のままなので、公開済みの行は「レビュー待ち」に戻さない
        payload["status"] = "作り直し済み" if prev_status == PUBLISHED else "レビュー待ち"
        payload["regen"] = False
        payload["regen_note"] = (f"{date.today().isoformat()} {args.regenerated_from} → "
                                 f"{fm.get('creator_version', '')} で作り直し")
        if args.old_doc_url:
            payload["note"] = f"旧版{args.regenerated_from}: {args.old_doc_url}"
    else:
        payload["status"] = "レビュー待ち"

    if not args.dry_run:
        snap = save_baseline(path, term, fm.get("creator_version", "unknown"))
        if snap:
            print(f"初稿を控えた: {snap}")

    res = post(env, payload, args.dry_run)
    if not res.get("ok"):
        sys.exit(f"update_row に失敗: {res}")

    print(f"完了: {gid} / status={payload['status']} / {args.doc_url}")
    if args.regenerated_from and prev_status == PUBLISHED:
        print("公開中の記事なので、WPへの反映は中身を確認してから "
              f"「@用語くん {term} をWP下書きに」で進めること")
    return 0


if __name__ == "__main__":
    sys.exit(main())
