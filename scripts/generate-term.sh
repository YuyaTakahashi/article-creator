#!/bin/bash
# 指定した用語1件を article-creator でドラフト化する（オンデマンド）
# 使い方: bash scripts/generate-term.sh "人工的希少性"
#   用語DBに無ければ自動で追加してから生成する。Doc化→用語DB書き戻しまで行う（Slack投稿はしない）。
set -uo pipefail

BASE=/Users/takahashi_yuya/workspace/article-creator
TERM="${1:-}"
if [ -z "$TERM" ]; then
  echo "使い方: bash scripts/generate-term.sh \"用語名\""
  exit 1
fi

TODAY=$(date "+%Y-%m-%d")
mkdir -p "${BASE}/logs"
LOG="${BASE}/logs/generate-term-${TODAY}.log"

cd "${BASE}" || exit 1
echo "[$(date)] 単発生成: ${TERM}" >> "${LOG}"

# 現行レシピ版を用語くん(GAS)に知らせる。版が上がっていれば用語くんがチャンネルに一報を入れる。
bash "${BASE}/scripts/sync_recipe_version.sh" "${LOG}"

# 1記事あたりのトークン量を残す（2026-12-20）。GPT 側は scripts/token_log.py が logs/token-usage.tsv に書く。
export TOKEN_LOG_TERM="${TERM}"
JSON_OUT=$(mktemp)
claude -p "$(cat "${BASE}/pipeline/generate-term-prompt.md")

対象用語: ${TERM}" \
  --dangerously-skip-permissions --output-format json > "${JSON_OUT}" 2>> "${LOG}"
python3 - "${JSON_OUT}" "${TERM}" >> "${LOG}" 2>&1 <<'PY'
import json, sys, datetime
from pathlib import Path
d = json.loads(Path(sys.argv[1]).read_text())
print(d.get("result", ""))
u = d.get("usage", {}) or {}
log = Path("logs/token-usage.tsv")
new = not log.exists()
with log.open("a") as f:
    if new:
        f.write("日時\t呼び出し元\t対象\tモデル\t入力\t出力\t備考\n")
    inp = u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
    note = f"cache_read={u.get('cache_read_input_tokens', 0)} cache_create={u.get('cache_creation_input_tokens', 0)} cost_usd={d.get('total_cost_usd', '')} turns={d.get('num_turns', '')}"
    f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S}\tclaude -p\t{sys.argv[2]}\tclaude\t{inp}\t{u.get('output_tokens', 0)}\t{note}\n")
PY
rm -f "${JSON_OUT}"

echo "[$(date)] 単発生成 終了 (exit $?)  ログ: ${LOG}" >> "${LOG}"
echo "完了。ログ: ${LOG}"
