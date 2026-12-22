cd ~/workspace/article-creator/experiments/free-write-2026-12-21
D=~/workspace/article-creator/drafts
for f in step2/free_r3.md ai-evals-step3/free_r4.md "$D/ヤーキズ＝ドッドソンの法則.md" "$D/intermittent-reinforcement.md" "$D/シグニファイア.md" "$D/FDE.md" "$D/System-of-Engagement.md" "$D/LLM as a Judge.md" "$D/努力ヒューリスティック.md" "$D/マタイ効果.md" "$D/恒常的注意力分散.md" "$D/オントロジー.md"; do
  python3 min_desc.py "$f" 2>&1; echo ---
done > min-desc/result.txt
echo DONE >> min-desc/result.txt
