"""不具合の掃除（2026-11-29・prune #1）。旧文が1回だけ見つからなければ何も書かずに止まる。"""
import sys, shutil
from pathlib import Path

H = Path.home() / '.claude/skills'
AC = H / 'article-creator/SKILL.md'
CR = H / 'article-critic/SKILL.md'
TPL = Path('.agent/skills/article-critic/references/template-critic.md')
RDR = Path('.agent/skills/article-critic/references/reader-critic.md')
MAN = Path('prompts/recipe-manifest.txt')
out = {}

def rep(t, old, new, label):
    n = t.count(old)
    if n != 1:
        sys.exit(f'止めた: {label} が {n} 回')
    return t.replace(old, new)

# --- article-creator SKILL.md ---
t = AC.read_text()
a = t.index('### 0-2. .env の読み込み'); b = t.index('---\n\n## Step 1: 引数を対話で収集')
t = t[:a] + '### 0-2. カテゴリフィールド名\n\n用語集の投稿タイプは `glossary` で、カテゴリのフィールド名は `glossary-category` に固定する（CLAUDE.md「カテゴリのタクソノミー名」）。記事の生成では WordPress にアクセスしない。以降の `CATEGORY_FIELD` はこの値を指す。\n\n' + t[b:]
t = rep(t, '  0.5 = 一般向け（デフォルト）\n  1.0 = 専門教授レベル\n```\n\n数値以外・範囲外なら 0.5 にフォールバックする。',
        '  0.3 = 一般向けより少しやさしい（デフォルト。月曜・金曜のバッチも 0.3）\n  0.5 = 一般向け\n  1.0 = 専門教授レベル\n```\n\n数値以外・範囲外なら 0.3 にフォールバックする。', 'difficulty の質問')
t = rep(t, '  0.5 = ビジネスパーソン（デフォルト）\n  1.0 = 熟練エンジニア\n```\n\n数値以外・範囲外なら 0.5 にフォールバックする。',
        '  0.3 = 一般ユーザー寄りのビジネスパーソン（デフォルト。バッチも 0.3）\n  0.5 = ビジネスパーソン\n  1.0 = 熟練エンジニア\n```\n\n数値以外・範囲外なら 0.3 にフォールバックする。', 'it の質問')
t = rep(t, 'difficulty（default 0.5） |', 'difficulty（default 0.3） |', 'Step 5 の difficulty')
t = rep(t, 'it（default 0.5） |', 'it（default 0.3） |', 'Step 5 の it')
t = rep(t, 'Step 3 のプロンプトに差し込む', 'Step 4 のプロンプトに差し込む', '2-4 の参照')
t = rep(t, 'Step 2 を中断して Step 3 以降を', 'Step 2 を中断して Step 4 以降を', '2-5 の参照')
a = t.index('## Step 3: 重複チェック'); b = t.index('## Step 4: 情報収集')
t = t[:a] + t[b:]
t = rep(t, '`verdict: pass` かつ 12〜14点の軸あり', '`verdict: pass` かつ 11〜14点の軸あり', 'Critic の判定の穴')
t = rep(t, '本文の「用語（English）とは」の併記はレビューで外されることが多く、本文から拾う方法ではEnglish欄が空になっていた（2026-10-25 ホットハンド現象）', '', 'english 欄の日付つき理由')
t = rep(t, '書き込みは Write ツールで行う。完了したら `present_files` でユーザーに直接見せる。', '書き込みは Write ツールで行う。', 'present_files')
t = rep(t, 'mcp__cowork__present_files / ', '', '注意事項の present_files')
t = rep(t, '2-5 のフォールバックに従って静かに WebSearch ベースに切り替える', '2-5 のフォールバックに従って WebSearch ベースに切り替え、理由を1行で報告する', '静かに')
lines = t.split('\n'); hit = [i for i, l in enumerate(lines) if l.startswith('- 用語DBパイプライン（Doc化')]
if len(hit) != 1: sys.exit('止めた: 完了報告の generate-term 行')
del lines[hit[0]]; out[AC] = '\n'.join(lines)

# --- article-critic SKILL.md ---
t = CR.read_text()
t = rep(t, 'article-creatorのStep 3末尾（リライト後のセルフチェック時）、article-creatorのStep 6直前（MDファイル保存前の最終ゲート）',
        'article-creatorのStep 5.5（リライト後）、article-creatorのStep 8.5（MDファイル保存前の最終ゲート）', 'critic の Step 参照')
t = rep(t, '3回目で通過しない場合は「要人間判断」フラグつきで通過させる。',
        '2回再生成しても通過しない場合は「要人間判断（escalate）」を返し、呼び出し元はDoc化・用語DB反映に進まない。', 'escalate')
t = rep(t, '事実誤りの検出と修正は article-creator の Step 4「ファクトチェックと自動修正」で済ませる前提。記事Criticは「テンプレ・文章・読み手目線」の3軸だけを見る。',
        '事実誤りの検出と修正は article-creator の Step 6（出典台帳と成立条件での照合）が担う。記事Criticは「テンプレ・文章・読み手目線・読みやすさ」の4軸だけを見る。', 'ファクトチェックの参照')
out[CR] = t

t = TPL.read_text()
out[TPL] = rep(t, 'article-creator のテンプレート（SKILL.md Step 6 参照）', 'article-creator のテンプレート（prompts/02_polishing.md の記事構成フォーマット）', 'template-critic の参照')
t = RDR.read_text()
out[RDR] = rep(t, 'デフォルト 0.5 / 0.5 を想定して評価する', 'デフォルト 0.3 / 0.3（article-creator の既定値）を想定して評価する', 'reader-critic の既定値')

t = MAN.read_text()
t = rep(t, '#   scripts/*.py                         … 画像生成・投稿の実装で、書きぶりを決めないため',
        '#   scripts/*.py                         … 画像生成・投稿の実装で、書きぶりを決めないため（gpt_write.py だけは書き直しの指示を持つので入れる）', 'manifest のコメント')
t = rep(t, '\nCLAUDE.md\n', '\nCLAUDE.md\nscripts/gpt_write.py\n', 'manifest の一覧')
out[MAN] = t

for p, s in out.items():
    p.write_text(s); print('書き換えた:', p)
shutil.copy(AC, 'cowork-skills/article-creator/SKILL.md')
shutil.copy(CR, 'cowork-skills/article-critic/SKILL.md')
for n in ['template-critic.md', 'reader-critic.md']:
    shutil.copy(f'.agent/skills/article-critic/references/{n}', f'cowork-skills/article-critic/references/{n}')
print('cowork-skills を同期した')
