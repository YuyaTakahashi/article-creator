「ラーニング・バイ・ティーチング」の記事を、いまのレシピ（v28）で試しに書き直す。作業ディレクトリは /Users/takahashi_yuya/workspace/article-creator。v26 版との比較が目的なので、材料は v26 と同じものを使い、本番のファイルや用語DBには触らない。

`article-creator` スキル（~/.claude/skills/article-creator/SKILL.md）を無人モードで実行する。次の点だけ通常と変える。

- 対話質問はしない。topic=ラーニング・バイ・ティーチング、context=空、difficulty/it=0.3
- Step 1.5（重複チェック）と Step 2（リサーチ）は飛ばす
- Step 4 は、既存の `research/ラーニング・バイ・ティーチング_claims.md` と `research/ラーニング・バイ・ティーチング_conditions.md` を台帳とメモとしてそのまま使い、初稿だけを書く。この2ファイルは書き換えない。新しい出典を足さない
- Step 5・5.5・6・7・8・8.5 は通常どおり行う（article-critic は2回とも通す。Critic のログは通常の場所に残してよい）
- Step 9 の保存先は `experiments/rewrite-lbt-2026-11-29/ラーニング・バイ・ティーチング_v28.md` にする。`drafts/` は上書きしない。保存後に `python3 scripts/stamp_version.py "experiments/rewrite-lbt-2026-11-29/ラーニング・バイ・ティーチング_v28.md"` でレシピ版を刻む
- Step 10（Doc化・用語DB）と画像生成は行わない

最後に、Critic の判定（各回の verdict と点数）と Step 6 の照合修正の要約を標準出力に出す。
