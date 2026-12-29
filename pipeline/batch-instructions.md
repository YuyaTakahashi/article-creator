# UX用語バッチ生成パイプライン（用語DB → 記事生成 → Googleドキュメント）

2026-07-17 設計。7/13 AIエージェント会議（大本あかねさん×yuya）で合意した分業体制を実装する。
「AIが記事を量産し、人間はスプレッドシートとGoogleドキュメントだけで選別・レビューする」ことをゴールとする。
レビュアー（あかねさん・鹿児島さん）はClaude環境を必要としない。

## 全体アーキテクチャ

```
[提案]   用語くん（Slack app + GAS）／人間のシート直記入
            │ 用語を追記
            ▼
[DB]     スプレッドシート「UX TIMES 用語DB」（提案中＝これから書く用語の待ち行列）
            │ 提案中の行を処理順に取得（承認チェックは廃止）
            ▼
[生成]   Coworkバッチ（yuyaのMac・スケジュールタスク）
         article-creator無人モード（関門の確認まで） → article-review自動推敲
            │ drafts/{topic}.md 保存（アーカイブ兼WP投稿素材）
            ▼
[レビュー] Googleドキュメント（フォルダ「記事ドラフト」）
         あかねさんが編集 → シートのステータスを「公開OK」へ
            │
            ▼
[公開]   DocをMDに再取込 → post_to_wp.py（ローカル実行）→ WP下書き → WP上で公開
```

## 固定ID

| リソース | ID / URL |
|---|---|
| 用語DBシート | `1GEhserUiXQIHG8xNl2jUdLvrD2fHzeWXGkdJ_sZGCgY` |
| 記事ドラフトフォルダ | `1tQU3-ts3mU6YusLFjijNDNGzdcf-y-GS` |
| 親フォルダ | `1ZJM_GhPN2ku7NESBsDq8l7QgtuGCIM51` |

## シートの列とステータス

列（A–L）: `ID / 用語 / 英語名 / 補足・文脈 / 提案元 / 提案日 / 生成する / ステータス / 記事Doc / WP URL / 生成日 / 備考`
列（M–R, 公開OK→WP下書き作成・画像入れに使用）: `slug / excerpt / category_id / featured_media / wp_post_id / eyecatch_prompt`（生成時に update_row でフロントマターから埋める。R「eyecatch_prompt」はClaude無しで画像を自作する人向けの元プロンプト）
列（S–V, レシピ版管理）: `生成バージョン / レシピhash / 作り直し / 作り直しメモ`
G「生成する」列は、Slackの生成リクエスト（`@用語くん ◯◯ の下書き作って`）で TRUE が立つフラグ。月曜バッチが最優先で拾い（金曜バッチはこれがある時だけ走る）、生成後に update_row の `flag:false` で消化する。
U「作り直し」列は、Slackの作り直しリクエスト（`@用語くん ◯◯ を最新版で作り直して`）で TRUE が立つフラグ。**すでに下書きがある用語を、最新レシピで書き直す**ためのもので、G列（下書きがまだ無い用語の新規生成）とは別物。生成後に update_row の `regen:false` で消化する。
S「生成バージョン」列には、その記事を作ったときのレシピ版（`v3` など）が入る。空欄はバージョン管理を始める前に作った記事を指す。

| ステータス | 意味 | 遷移させる主体 |
|---|---|---|
| 提案中 | 用語くん・人間が提案した直後 | 用語くん／人間 |
| レビュー待ち | 記事を生成しDoc化済み | パイプライン |
| 公開OK | 人間がDocレビューを終えた | 人間 |
| 下書き作成済み | スプシメニューでGASがWP下書きを作成した | メニュー(GAS) |
| 公開済み | WPで公開した | パイプライン／人間 |
| 作り直し済み | 公開中の記事を最新レシピで書き直し、新しいDocがレビュー待ち | パイプライン |
| 見送り | 重複・不適合などで生成しない | パイプライン／人間 |

## バッチ実行手順（Cowork側）

### Step 1: シート読取

`read_file_content`（Drive連携）でシートを読み、**ステータス=提案中** の行を抽出する（承認チェック「生成する」は廃止。G列は使わない）。
処理順は **⓪ 作り直しリクエスト（U列=TRUE）を最優先 → ① Slackで用語くんに追加された用語（提案元に「Slack」を含む）を優先 → ② 残りは登場回数（備考に記録した本数）が多い順、同数ならID昇順**。
作り直しは1回の実行で**最大2件**までにする（レビューする人の負担が新規生成より重いため）。**新規と合わせて1回3件が上限**で、作り直しが入った週は新規の本数を減らす。あふれた分はフラグが立ったまま残り、次の実行で拾われる。
**1回の実行で最大3本**を処理する（**毎週月曜10:00に自動実行**。増やすときはMTG合意後に変更する）。

### Step 2: 記事生成（article-creator 無人モード）

article-creator の Step 1〜6 を以下の差分つきで実行する：

- 対話質問（AskUserQuestion）は一切行わない。topic=シートの用語、context=補足・文脈、difficulty/it=0.3
- Step 0-b のディープリサーチ（NotebookLM/Chrome）は無人実行では壊れやすいため、**WebSearchによるソース収集で代替**する。重要用語は後から手動でディープリサーチつき再生成できる
- WP重複チェックで既存記事が見つかったら、生成せず**ステータス=見送り**＋備考に既存記事URLを書いて次へ進む
- article-critic は通さない。代わりに Step 9.7 で `python3 scripts/check_gates.py` を必ず通す（必須の不合格はすべて直し、直す候補は1周だけ直す）。必須の不合格が残るか、確認できなかったときは、Doc化せず記録する。
- Step 4 で出典台帳 `research/{topic}_claims.md` と成立条件メモ `research/{topic}_conditions.md` を必ず作り、Step 6 の照合（台帳に無い事実文の削除・条件を満たさない例の差し替え）を省略しない。事実と用語の範囲を止めるゲートはここにしかない（Step 9.7 は見ない）
- **`reviewed_at` は付与しない。** これは article-review を実際に通した証跡であり、`scripts/mark_reviewed.py` だけが刻む。生成段で書くと、推敲していない記事が投稿ゲートを通ってしまう
- 必須の不合格が残った記事は**Doc化せず**、yuyaへの報告にのみ出す

`drafts/{topic}.md` への保存は従来どおり行う（フロントマター・アイキャッチプロンプトはWP投稿時に使うため、MDが正式なアーカイブとなる）。

**保存したら必ずレシピ版を刻む**（どの版で書いたかを記事側に残さないと、あとで作り直す判断ができない）：

```bash
python3 scripts/stamp_version.py "drafts/{topic}.md"
```

これで `creator_version` / `recipe_hash` / `generated_at` がフロントマターに入る。刻印した `creator_version` は Step 4 の書き戻しでそのまま送る。

#### 作り直し（U列=TRUE）のときの差分

1. 上書きされる前に、いまの `drafts/{topic}.md` を `drafts/_archive/{topic}_{旧版}_{YYYY-MM-DD}.md` へ退避する（旧版が消えると前後比較ができなくなる）
2. 生成は新規と同じ手順で行う。前の本文は参照せず、最新レシピでゼロから書く
3. 刻印は作り直し元の版を添えて行う：`python3 scripts/stamp_version.py "drafts/{topic}.md" --regenerated-from {旧版}`

### Step 3: Googleドキュメント化

1. 貼り付け用のMDを組み立てる。手で作らず必ずスクリプトに作らせる。フロントマターの除去・`# {タイトル}`・レビュー案内の1行・**レシピ版の1行**をまとめて付ける

   ```bash
   python3 scripts/make_doc_md.py "drafts/{用語}.md"
   # 作り直し（U列=TRUE）のとき: --old-doc-url "{旧DocURL}"
   ```

   版の行はこの形で入る。どのDocを開いても、どのレシピで書かれた記事かがDocだけで分かるようにするためで、消さない：
   `*（版：v15 ／ レシピhash 7fe2c26a0557 ／ 生成日 2026-09-07 ／ この行はレビュー用で、WordPressには載りません）*`
2. 書き出された `pipeline/doc-ready/{用語}.md` の中身をそのまま使い、`create_file`（Drive連携）で `contentMimeType: text/markdown`・`parentId: 記事ドラフトフォルダ` を指定して作成する（自動でGoogleドキュメントに変換される）

提唱者の肖像や挿絵の `<figure>` は、このスクリプトがDoc用の本文から外す（アイキャッチと挿絵は Step 3.5 で画像としてDocに入れ直す）。Docに入れると画像とキャプションが次の段落とつながり、用語くんがWP下書きにするときにキャプションの文字だけが本文に残るため。肖像は Step 4 の `register_draft.py` が用語DBのX列（肖像）へJSONで控え、用語くんがWP下書きにするときに `## 語源・提唱者` の元の位置へ差し込む（Wikimedia の画像はWPメディアへ複製する）。

Step 2 の刻印を飛ばしているとスクリプトが止まる。止まったら stamp_version.py をやり直してから組み立て直す。

作り直し（U列=TRUE）のときは、**旧Docを消さず新しいDocを作る**。人が旧Docに入れた編集を消さないためで、`--old-doc-url` を付けると版の行の後ろに次が足され、どちらが新しいか分かる：

`*（{新版} で作り直した版です。前の版はこちら: {旧DocのURL}）*`

用語DBのI列（記事Doc）は新Docに差し替え、旧DocのURLは備考(L列)に `旧版{旧版}: {旧DocURL}` の形で残す。

### Step 3.5: アイキャッチ候補と挿絵をDocに入れる

レビューする人がDocの中で画像を見比べ、使わない画像を消すだけで済むようにする。残った画像は、用語くんがWP下書きにするときにWPメディアへ上げる（wp分割ラインより前の先頭の画像がアイキャッチ、本文の画像は挿絵）。画像が無いままWP下書きになり、Claudeを持つ人が別工程（`/glossary-wp-images`）で入れるまで公開できなかったのを解消するための工程。

画像の中に、画像生成AIで文字を描かせない。Geminiに日本語のタイトルやラベルを描かせていたころは、文字化け・重複・位置のずれで作り直しが多かった。

- アイキャッチ：Claudeが **SVG** で描く（タイトル文字が要るため。文字と配置をコードで決められる）。描き方は `style-guide-eyecatch.md` の「SVGで描くアイキャッチ」
- 挿絵：**OpenAI（gpt-image-2）** に文字なしで描かせる。ClaudeのSVGでは図が粗く、絵として見られるものにならなかった

1. 挿絵の計画を `drafts/{slug}-images.json` に書く。内容の中心になる **2〜3セクション** を選ぶ（「最小限の説明」「語源・提唱者」「関連用語」は除く）。`prompt` は英語で、**そのセクションの本文が挙げている例** を、文字なしで伝わる場面として描写する（人・物・位置関係・対比）。挿絵は Step 6 の照合を終えた本文から作り、`research/{topic}_conditions.md` の通し例と同じ場面にする。成り立つ条件（例: 選択肢が2つある、合図の位置は答えと無関係）が絵の中で見えるように、人・物の配置で描き分ける。文字・ラベル・数字を描かせる指示は書かない（絵柄と「文字なし」はスクリプトのテンプレートが付ける）

   ```json
   {"illustrations": [
     {"heading": "効果", "after": "<絵が説明している段落の書き出し15字ほど>",
      "prompt": "<その段落の例を、文字なしで伝わる場面として描く英語の説明>"}
   ]}
   ```

   `heading` はDocの `##` 見出しの文字と同じにする。`after` には、**その絵が説明している段落**の書き出しを、本文からそのまま15字ほど写す。挿絵はその段落の直後に入る。見出しの直後に絵を置くと、読み手は絵を見てから説明を読むことになり、何の絵かが分からないため（2026-10-25 ホットハンド現象で、人が挿絵を説明の段落の後ろへ動かした）。段落が見つからないときは見出しの直後に入り、`send` が警告を出す。
2. アイキャッチを2案、SVGで描く：`drafts/{slug}-eyecatch-1.svg` と `drafts/{slug}-eyecatch-2.svg`（1024×1024）。2案は構図かモチーフを変える
3. アイキャッチをPNGにし、挿絵を作る

   ```bash
   python3 scripts/doc_images.py render "drafts/{用語}.md"     # アイキャッチ（Chromeで描画）
   python3 scripts/doc_images.py generate "drafts/{用語}.md"   # 挿絵（OpenAI）
   ```

4. できたPNGを Read で見て確かめる。アイキャッチははみ出し・重なり・文字の位置を見て、SVGを直して `render` し直す。挿絵は、文字が描かれている・本文の例と合わない・成立条件を満たさない場面を描いている（隣の用語の絵になっている）・何の絵か分からないものだけ、`prompt` を直して作り直す（1枚につき1回まで。`--only illust-2` のようにキーを指定する）。作り直しても直らない挿絵は計画から外す
4.5 挿絵に日本語のラベルを重ねる。画像生成AIには文字を描かせず、生成した画像を Read で見てから、指したい要素の近くに短い札を置く（文字はスクリプトがヒラギノで描く）。
   - 札の文言は、本文の通し例の言葉から取る（例: 「見えない指示」「要約に紛れ込む」「記憶に残る」）。1枚に2〜3個、1つ8文字まで（スマホで読める大きさで描くので、多いと絵を隠す）
   - `images.json` の各挿絵に `"labels": [{"text": "見えない指示", "x": 0.05, "y": 0.67}]` を足す。x・y は札の左上の位置で、画像の幅・高さに対する割合
   - 札は、指す要素のすぐ近くで、絵の主要な要素に重ならない位置に置く

   ```bash
   python3 scripts/doc_images.py label "drafts/{用語}.md"
   ```

   できたPNGを Read で見て、札が要素を隠していたら x・y を直して `label` をやり直す（生成直後の画像 `*_raw.png` から毎回描き直すので、札は重ならない）

   Doc化したあとに挿絵だけを直したときは `send --illustrations-only` で送り直す（人が選んだアイキャッチ候補を消さない）
5. Docへ送る（送る前に、前回入れた画像をDocから消すので、送り直しても重ならない）

   ```bash
   python3 scripts/doc_images.py send "drafts/{用語}.md" --doc-url "{DocURL}"
   ```

画像の生成やDocへの差し込みに失敗しても、記事の生成は止めない。失敗した件はログに残し、Step 4 に進む（画像なしのDocでもWP下書きにはできる）。

### Step 4: シート書き戻し

単発生成（`scripts/generate-term.sh`）や Cowork のスキル経由では、次の1コマンドで済む。
フロントマターの読み取り・行の特定（無ければ新規追加）・全項目の書き戻しをまとめて行う。

```bash
python3 scripts/register_draft.py "drafts/{用語}.md" --doc-url "{DocURL}"
# 作り直しのとき: --regenerated-from v0 --old-doc-url "{旧DocURL}"
```

バッチから複数件を処理するときは、次のように GAS Webhook（`pipeline/gas-webhook.gs` をシートにデプロイしたもの）を **Desktop Commander経由のローカルcurl** で直接叩いてもよい：

```bash
curl -s -X POST "{GAS_WEBAPP_URL}" -H "Content-Type: application/json" -d '{
  "token": "{SECRET_TOKEN}",
  "action": "update_row",
  "id": "G-XXX",
  "status": "レビュー待ち",
  "doc_url": "{DocのURL}",
  "generated_at": "YYYY-MM-DD",
  "slug": "{フロントマターのslug}",
  "excerpt": "{フロントマターのexcerpt=最小限の説明}",
  "category_id": {フロントマターのcategory_id},
  "featured_media": {フロントマターのfeatured_media},
  "wp_post_id": {あれば},
  "eyecatch_prompt": "{フロントマターのeyecatch_prompt}",
  "creator_version": "{フロントマターのcreator_version}",
  "recipe_hash": "{フロントマターのrecipe_hash}",
  "flag": false
}'
```

作り直し（U列=TRUE）のときは、これに加えて次を送る：

- `"regen": false` … 作り直しリクエスト（U列）の消化
- `"status"` … 元が **公開済み** だった場合は `"作り直し済み"`（WPで公開中の本文は旧版のままなので「レビュー待ち」にはしない）。それ以外は `"レビュー待ち"`
- `"note"` … `旧版{旧版}: {旧DocURL}` を残す
- `"regen_note"` … `{YYYY-MM-DD} {旧版} → {新版} で作り直し`

`slug / excerpt / category_id / featured_media / wp_post_id / eyecatch_prompt` は、後段の「公開OK→WP下書き作成」（Phase 3）や画像入れでGAS・人が使う。
生成時にフロントマターから必ず一緒に送り、シートのM〜R列を埋めておく（Docにはフロントマターが残らないため、シートが唯一の取得元になる）。`eyecatch_prompt`（R列）は、Claude Codeが無い人がChatGPT/Geminiで自分で画像を作るときの元プロンプトになる。`flag:false` は生成リクエスト（G列）の消化。

GAS未デプロイの間は、書き戻し内容をチャットで報告してyuyaに手動更新を依頼する（ブロッカーにしない）。
Coworkサンドボックスから外部HTTPSは403になるため、**curlは必ずローカル（Desktop Commander）で実行する**。

### Step 5: 週次ダイジェストをSlackに投稿（用語くん名義）

3本ぶんの生成・Doc化・`update_row`書き戻しが終わったら、**用語くん名義でSlackにまとめて投稿**する。
bot token は用語くん(GAS 1q0O)側にあるので、ローカルからは用語くんの `notify` アクションに投稿を委譲する：

```bash
curl -s -X POST "{GAS_WEBAPP_URL}" -H "Content-Type: application/json" -d '{
  "token": "{GAS_TOKEN}", "action": "notify",
  "channel": "{Slack投稿先チャンネルID}",
  "text": ":sparkles: 今週のドラフト、3本できたよ！レビューして「公開OK」にしてね\n• {用語A} → {DocURL}\n• {用語B} → {DocURL}\n• {用語C} → {DocURL}"
}'
```

既存重複で見送った用語があれば、本文末尾に「（今週は {用語} を既存重複で見送り）」と一言添える。

### Step 6: 完了報告

処理した用語・ステータス・DocURL・見送り/保留の理由を簡潔に報告する。criticスコア等の内部情報は出さない（escalate時を除く）。

## 公開フロー（Phase 3・スプシメニューでGASがWP下書きを作成）

レビュアーがDoc編集を終えたら、シートで対象行を1つ選び **メニュー「用語くん」→「▶ 選択行をWP下書きに送る」** を押す。GAS（`publishRowToWpDraft_`）が次を行う：

1. M〜Q列（slug/excerpt/category_id/featured_media/wp_post_id）とI列のDoc URLを読む
2. DocをMarkdownとしてエクスポート（Drive export `text/markdown`）し、冒頭のレビュー案内行を除去
3. 本文をHTML化（ルビ `英字¥カナ¥`→`<ruby>`、`wp分割ライン`→`<!--nextpage-->`、見出しはh2起点）
4. `POST {WP_SITE_URL}/wp-json/wp/v2/{WP_POST_TYPE}` に `status:draft` で送る（`wp_post_id` があれば更新し、WP側の公開状態は保持）
5. 返ってきた WP URL と `wp_post_id` をシート（J列・Q列）に書き戻し、ステータスを「下書き作成済み」に更新
6. 最終公開はWP管理画面で人間が行う

WP認証はGASのスクリプトプロパティに置く: `WP_SITE_URL / WP_USER / WP_APP_PASS / WP_POST_TYPE(=glossary) / WP_CATEGORY_FIELD(=glossary-category)`。
初回メニュー実行時に Drive読取スコープの認可ダイアログが出る（一度きり）。

補足:
- **Docへ移した後の本文はDoc側が正**。`wp_post_id` 付きの再生成・上書きはAI側から原則行わない（人間の編集を消す事故防止）。
- GASのmd→HTMLは `post_to_wp.py` ほど枯れていないので、**最初の1本は生成物をWPプレビューで確認**してから運用に乗せる。品質が要る用語は従来どおりローカル `post_to_wp.py` 経路も併用できる。
- `## 関連用語` の `>`（引用符）復元はGAS側で未対応。必要ならDoc側で残す運用にするか、後で対応を追加する。

## 用語くん（Phase 2・GAS + Slack app）

- 実装場所: UX DAYS TOKYO側Slackワークスペース（Cowork連携外のため独立実装）
- GAS雛形: `pipeline/gas-webhook.gs`（受付・書き戻し・Slack通知・週次ダイジェストまで実装済み。Slackメンション受付はTODOコメント参照）
- AI提案の頭脳はCowork側が担う: 週次ジョブが既存記事の「関連用語の未作成リンク」等から候補を抽出し、GAS `add_term` でシートに積む → 用語くんがSlackに提案を投稿する

## 残作業チェックリスト

- [ ] yuya: シート・フォルダをあかねさんに共有する（OPENLOGIアカウントの外部共有制限に注意。不可ならUX DAYS TOKYO側アカウントで作り直し、IDをこのファイルで差し替える）
- [x] yuya: シートにApps Scriptをclaspでデプロイ、URLとトークンを `.env` に追記済み（`GAS_WEBAPP_URL` / `GAS_TOKEN`）。デプロイ実体は `pipeline/gas/`（gitignore）
- [ ] yuya: WP下書き用にGASのスクリプトプロパティを設定（`WP_SITE_URL` / `WP_USER` / `WP_APP_PASS` / `WP_POST_TYPE=glossary` / `WP_CATEGORY_FIELD=glossary-category`）→ メニュー「▶ 選択行をWP下書きに送る」で初回認可を通し、1本テスト
- [ ] MTG合意後: スケジュールタスク登録（平日朝1本を推奨）
- [ ] Phase 2: Slack appを作成し用語くんを常駐させる（用語くん経由で「公開OK」を伝える経路もここで開通）
