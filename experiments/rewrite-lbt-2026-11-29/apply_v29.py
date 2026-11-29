"""v29：書き上げたあとに GPT へ「平易な表現に書き直して」とだけ頼み、照合をかけ直す工程を入れる。"""
import sys, shutil
from pathlib import Path

AC = Path.home() / '.claude/skills/article-creator/SKILL.md'
GE = Path('scripts/gpt_edit.py')
RG = Path('scripts/regenerate_gpt.py')
MAN = Path('prompts/recipe-manifest.txt')
out = {}

def rep(t, old, new, label):
    if t.count(old) != 1:
        sys.exit(f'止めた: {label} が {t.count(old)} 回')
    return t.replace(old, new)

t = GE.read_text()
t = rep(t, '"""書き上がった記事を、GPT に「添削して」とだけ頼んで平易にする（2026-11-29）。',
        '"""書き上がった記事を、GPT に「平易な表現に書き直して」とだけ頼んで平易にする（2026-11-29・v29）。', 'docstring')
t = rep(t, 'yuya が ChatGPT に「添削して」とだけ頼んだ版が、ルールを積んだ生成より平易だったため、その頼み方を API で再現する。',
        'yuya が ChatGPT に短く頼んで直した版が、ルールを積んだ生成より平易だったため、API で再現する。\nAPI（gpt-6.1-sol）では「添削して」だと軽い校正で終わり、「平易な表現に書き直して」で平易さが近づいた（experiments/rewrite-lbt-2026-11-29）。', 'docstring2')
t = rep(t, 'ASK_WORD = "添削して"', 'ASK_WORD = "平易な表現に書き直して"', '既定の頼み方')
t = rep(t, '（既定は「添削して」）', '（既定は「平易な表現に書き直して」）', 'help')
out[GE] = t

t = AC.read_text()
STEP = """## Step 9.5: GPT で平易な表現に書き直し、照合をかけ直す（v29）

ルールを積んだ生成は硬くなりやすい。GPT にルールを渡さず「平易な表現に書き直して」とだけ頼むと、構成と通し例を残したまま語と文が平易になる（experiments/rewrite-lbt-2026-11-29）。保存とレシピ版の刻印を終えたファイルに対して行う。

1. 次を実行する。OpenAI の API を使うので、Cowork では Desktop Commander の start_process で Mac 上で実行する。本文を書き直し、`excerpt` を最小限の説明に合わせ、フロントマターに `edited_by` を足す。

```bash
cd "${REPO_BASH:-$HOME/workspace/article-creator}" && python3 scripts/gpt_edit.py "drafts/{ファイル名}.md"
```

2. 書き直したファイルに、Step 6 の照合をもう一度かける。直すのは、台帳に無い事実文と、台帳とずれた言い換え（範囲を広げた・言い切りを弱めた・数や条件を変えた）だけにする。言い回し・文の長さ・見出しの文言には手を入れない。article-critic は通し直さない（平易にした文を形の採点で戻さないため）。
3. 最小限の説明は20〜35文字・句点なし・名詞締めで、`excerpt` と一致しているかを確かめる。
4. スクリプトが止まったとき（API の失敗、分割ラインや見出しが崩れた）は、元のファイルのまま次へ進み、完了報告に「平易化：未実施（理由）」と書く。

照合で直した箇所は、Step 6 と同じく `[照合修正]` として報告する。

---

## Step 10: 用語DBへの反映"""
t = rep(t, '## Step 10: 用語DBへの反映', STEP, 'Step 10 の前')
out[AC] = t

t = RG.read_text()
t = rep(t, '    ap.add_argument("--skip-critic", action="store_true")\n',
        '    ap.add_argument("--skip-critic", action="store_true")\n    ap.add_argument("--skip-plain", action="store_true", help="GPT の平易化と照合のかけ直しを省く")\n', 'skip-plain 引数')
NEWSTEP = """    print(critic)
    # 6.2 GPT に「平易な表現に書き直して」とだけ頼み、Step 6 の照合をかけ直す（v29）
    if a.skip_plain:
        print("PLAIN: 省略（--skip-plain）")
    else:
        r = subprocess.run(["python3", "scripts/gpt_edit.py", str(md.relative_to(REPO)), "--model", a.model], cwd=REPO)
        print(recheck_facts(a.topic) if r.returncode == 0 else "PLAIN: 平易化に失敗した。元の本文のまま進める")
"""
t = rep(t, '    print(critic)\n', NEWSTEP, 'critic のあと')
FUNC = '''def recheck_facts(topic):
    """平易化のあと、article-creator の Step 6（出典台帳と成立条件での照合）だけをかけ直す。"""
    prompt = (f"作業ディレクトリは {REPO}。drafts/{topic}.md に、article-creator スキルの Step 6（出典台帳と成立条件での照合）だけを行う。"
              f"台帳は research/{topic}_claims.md、成立条件メモは research/{topic}_conditions.md。"
              "直すのは、台帳に無い事実文と、台帳とずれた言い換え（範囲を広げた・言い切りを弱めた・数や条件を変えた）だけにする。"
              "言い回し・文の長さ・見出しの文言には手を入れない。最小限の説明と excerpt を一致させる。"
              "出力の最後の1行は次の形にする: CHECK: 照合修正=<件数> <直した箇所の要約>")
    print("$ claude -p （照合のかけ直し）", flush=True)
    try:
        r = subprocess.run(["claude", "-p", prompt, "--dangerously-skip-permissions"],
                           cwd=REPO, text=True, capture_output=True, timeout=1200, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return "CHECK: 20分で終わらなかった。照合を手でかけ直す"
    lines = [l for l in r.stdout.splitlines() if l.startswith("CHECK:")]
    if lines:
        return lines[-1]
    tail = " / ".join(((r.stderr or "") + (r.stdout or "")).strip().splitlines()[-2:])
    return f"CHECK: 結果を読めなかった（{tail[:200]}）。照合を手でかけ直す"


def run_critic('''
t = rep(t, 'def run_critic(', FUNC, 'run_critic の前')
out[RG] = t

t = MAN.read_text()
out[MAN] = rep(t, '\nscripts/gpt_write.py\n', '\nscripts/gpt_write.py\nscripts/gpt_edit.py\n', 'manifest')

for p, s in out.items():
    p.write_text(s); print('書き換えた:', p)
shutil.copy(AC, 'cowork-skills/article-creator/SKILL.md')
print('cowork-skills を同期した')
