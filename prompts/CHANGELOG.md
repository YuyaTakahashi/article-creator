# article-creator レシピ変更履歴

記事の書きぶりを決めるプロンプト群（prompts/recipe-manifest.txt）の変更履歴。
各記事のフロントマター `creator_version` はここの版番号を指す。

## v36 — 2026-12-29

- 2026-12-29 版を据え置いたまま lock を更新（点数を用語DBの「採点の記録」に残し、レベルと配点を「チェック項目」シートから読むようにした（書きぶりは変えない）） — 対象: .agent/skills/article-creator/SKILL.md, prompts/06_gates.json, scripts/check_gates.py

article-critic の採点をやめ、必須項目の合否と直す候補の一覧（check_gates.py・06_gates.json）を Step 9.7 に入れた。最小限の説明の字数の書き残し（20〜35字）も30〜60字に直した

レシピhash: `798ae4d57e34`

変更されたファイル:
  - .agent/skills/article-creator/SKILL.md
  - prompts/06_gates.json（レシピに追加）
  - scripts/check_gates.py（レシピに追加）

## v35 — 2026-12-22

最小限の説明を30〜60字に広げ、型をGoogleのAI概要の定義文にそろえた

レシピhash: `7e63aa444a21`

変更されたファイル:
  - CLAUDE.md
  - prompts/01_information_gathering.md
  - prompts/02_polishing.md

## v34 — 2026-12-20

- 2026-12-20 版を据え置いたまま lock を更新（GPT の使用トークンを logs/token-usage.tsv に残す（token_log.py。書きぶりは変えない）） — 対象: scripts/gpt_edit.py, scripts/gpt_write.py, scripts/novice_read.py

読み手役チェックで削る：読み手役に『なくても分かった文』も挙げさせ、2回とも挙がり成立条件メモの条件・境界・通し例・説明の材料を運ばない文を削る／本文の字数をStep 9.6前の1.1倍までに収める／直せる詰まりが0件か前の周から減らなくなるまで周回（最大4周）（2026-12-20 ヒューマン・アウト・オブ・ザ・ループで、詰まりを埋める直しだけでは本文が2周で1.6倍に増えたことから）

レシピhash: `da6994414107`

変更されたファイル:
  - .agent/skills/article-creator/SKILL.md
  - prompts/02_polishing.md
  - prompts/04_novice_reader.md
  - prompts/05_novice_merge.md
  - scripts/novice_read.py

## v33 — 2026-12-20

読み手役チェックを2回読みに：読み手役を2回別々に読ませ、両方に出た詰まりだけを直す（novice_read.py --runs 2・05_novice_merge.md）／直すために足す文に、新しい語と台帳外の推論を入れない（P8・Step 9.6）／2回目で足した文が原因の詰まりは、文を足さずに言い換えか削除で直す（2026-12-20 ヒューマン・アウト・オブ・ザ・ループで、同じ記事でも詰まりが9件と11件にぶれ、直した版で足した文が新しい詰まりを生んだことから）

レシピhash: `ac9ee173eab1`

変更されたファイル:
  - .agent/skills/article-creator/SKILL.md
  - prompts/02_polishing.md
  - prompts/05_novice_merge.md（レシピに追加）
  - scripts/novice_read.py

## v32 — 2026-12-13

わかりやすい方に倒す：優先順位で『一読で分かり要点が残る』を範囲より上に／基礎事実の前提と断った単純化は台帳外でも可／まとめ（要点の再提示）を解禁し照合・Criticで削らない／新原則P8（前提を先に・中の物は動きで・前の言葉でつなぐ・具体→抽象・名前は後で・到達点・誤解の先回り・対比1行・根拠は主役から外す）／生成後に前提知識ゼロの読み手役（GPT）が詰まりを挙げるStep 9.6とnovice_read.pyを追加（2026-12-13 yuyaの指摘から）

レシピhash: `8a5eefa066cc`

変更されたファイル:
  - .agent/skills/article-creator/SKILL.md
  - .agent/skills/article-critic/references/readability-critic.md
  - .agent/skills/article-critic/references/reader-critic.md
  - prompts/02_polishing.md
  - prompts/04_novice_reader.md（レシピに追加）
  - scripts/gpt_write.py
  - scripts/novice_read.py（レシピに追加）

## v31 — 2026-12-06

- 2026-12-06 版を据え置いたまま lock を更新（gpt_write.py に文字コード宣言を追加（Python 3.9 の長い行の誤判定を回避。書きぶりは変えない）） — 対象: scripts/gpt_write.py

仕組み型の用語の前提は『それが無いと何が困るのか』：定義の直前か直後に1文で書き、困りごとより先に計算手順・先行手法との違いを出さない／先行手法は何が困ったかを添える／最初の文に未説明語を置かない（01 成立条件メモ・02 P6・gpt_write 指示5・読み手目線Critic 項目4。層正規化のv30評価から）

レシピhash: `3c395a92e009`

変更されたファイル:
  - .agent/skills/article-critic/references/reader-critic.md
  - prompts/01_information_gathering.md
  - prompts/02_polishing.md
  - scripts/gpt_write.py

## v30 — 2026-12-06

前提知識なしで読めるように：定義文・最小限の説明・導入の主語を抽象語（AI・機械・システム）にせず運用の形で書く／前提の一言は1回2文まで／数式は言葉の後・記号の意味と1回の計算つき（01・02 P6・gpt_write 指示5,7・読み手目線Critic 項目4。2026-11-30 大本さんとの会議）

レシピhash: `20b34c168ab0`

変更されたファイル:
  - .agent/skills/article-critic/references/reader-critic.md
  - prompts/01_information_gathering.md
  - prompts/02_polishing.md
  - scripts/gpt_write.py

## v29 — 2026-11-29

書き上げたあとに GPT へ「平易な表現に書き直して」とだけ頼み、照合をかけ直す工程（Step 9.5・regenerate_gpt 6.2）を入れる

レシピhash: `d6407165483e`

変更されたファイル:
  - .agent/skills/article-creator/SKILL.md
  - scripts/gpt_edit.py（レシピに追加）

## v28 — 2026-11-29

言い換えの厳格モードを外す：日常で目にする語と主題に含まれる語は言い換えない（01・02 P6・gpt_write 指示6・読み手目線Critic 項目3）

レシピhash: `79389b08e025`

変更されたファイル:
  - .agent/skills/article-critic/references/reader-critic.md
  - prompts/01_information_gathering.md
  - prompts/02_polishing.md
  - scripts/gpt_write.py

## v27 — 2026-11-29

- 2026-11-29 版を据え置いたまま lock を更新（不具合の掃除（Critic判定の穴・escalate統一・difficulty既定0.3・古い参照・Step 0のWPアクセス削除）と gpt_write.py をレシピ構成に追加（書きぶりは変えない）） — 対象: .agent/skills/article-creator/SKILL.md, .agent/skills/article-critic/SKILL.md, .agent/skills/article-critic/references/reader-critic.md, .agent/skills/article-critic/references/template-critic.md, scripts/gpt_write.py（レシピに追加）

- 2026-11-29 版を据え置いたまま lock を更新（article-critic が Mac の正本ルーブリックを読むようにした（書きぶりは変えない）） — 対象: .agent/skills/article-critic/SKILL.md

見出しの定型禁止・定義文の型・情緒表現の禁止をゆるめ、主語の採点を2通りに読める文に絞る

レシピhash: `e5a594ed486d`

変更されたファイル:
  - .agent/skills/article-critic/references/style-critic.md
  - prompts/02_polishing.md

## v26 — 2026-11-03

02の『特定企業名を書かない』が台帳の事例企業まで消していたため、対象を書き手の会社に限定

レシピhash: `0106aaa70d50`

変更されたファイル:
  - prompts/02_polishing.md

## v25 — 2026-11-03

v24の作例ルールで固有名詞の匿名化と断り書きの乱発が起きたため、台帳の固有名詞は名前のまま・作例の断りは1回までと明記

レシピhash: `b7ca5b9c0e7f`

変更されたファイル:
  - prompts/01_information_gathering.md
  - prompts/02_polishing.md

## v24 — 2026-11-03

わかりやすさの差分測定を受け、説明用の作例・事実のつなぎを許可、箇条書きと表を解禁、主語の付けすぎを抑える

レシピhash: `25eb70cdd491`

変更されたファイル:
  - .agent/skills/article-creator/SKILL.md
  - .agent/skills/article-critic/references/style-critic.md
  - prompts/01_information_gathering.md
  - prompts/02_polishing.md

## v23 — 2026-10-25

読み手目線Criticの項目5に因果の飛躍（台帳の条件語の言い換えによる飛躍を含む）を足す

レシピhash: `a6b1f5d5e2fb`

変更されたファイル:
  - .agent/skills/article-critic/references/reader-critic.md

## v22 — 2026-10-25

手計算の材料は数値で動く仕組みがある用語だけで探す

レシピhash: `176bf2863fb3`

変更されたファイル:
  - prompts/01_information_gathering.md

## v21 — 2026-10-25

Criticの指摘に[構成修正]と行番号を付け、[部分修正]は段落単位で差し替える

レシピhash: `3f36457ac4ef`

変更されたファイル:
  - .agent/skills/article-critic/SKILL.md

## v20 — 2026-10-25

台帳に説明の材料（前提・働き・手計算・たとえ・結果）と例の筋・応用例を集める／技術系用語は定義の前に前提1〜2文を許す（テンプレCritic）／Criticの指摘に[部分修正][要リサーチ]を付ける

レシピhash: `851bc041f543`

変更されたファイル:
  - .agent/skills/article-creator/SKILL.md
  - .agent/skills/article-critic/SKILL.md
  - .agent/skills/article-critic/references/template-critic.md
  - prompts/01_information_gathering.md

## v19 — 2026-10-10

文章スタイルCriticを読者基準に改めた（社内文書向けのOPENLOGI表記・一人称回数を外し、漢語の名詞の連なり・場面から入っているかを追加。「〜と呼ばれる」等の自然な受動態は減点しない）

レシピhash: `cec6936d256d`

変更されたファイル:
  - .agent/skills/article-critic/SKILL.md
  - .agent/skills/article-critic/references/style-critic.md

## v18 — 2026-10-04

- 2026-10-04 版を据え置いたまま lock を更新（P6 の確かめ方に、組織と一覧・文書を分けて説明する例を追加（書きぶりの方針は変えない）） — 対象: prompts/02_polishing.md

執筆ルールを原則7つ＋形式6つ＋関門3つに正規化（出典台帳・成立条件メモ・通し例）。要点を運ぶ評価文は出典の数値で言い直す。提唱者が名前だけになるときは所属を添える

レシピhash: `9810921f633c`

変更されたファイル:
  - .agent/skills/article-creator/SKILL.md
  - .agent/skills/article-critic/references/reader-critic.md
  - .agent/skills/article-critic/references/template-critic.md
  - .agent/skills/article-review/SKILL.md
  - CLAUDE.md
  - prompts/01_information_gathering.md
  - prompts/02_polishing.md

## v17 — 2026-09-26

ヘーゲルの弁証法と恒常的注意力分散の公開版から抽出(v17)。PR #18 の5点（リード文3段落・語源の固有情報の採否・誰に効くかの枠を写さない・誰と使うかの採否・予告文と二段構え）に加え、定義セクションはリード文の例の続きで書き否定形の見出しにしない、冒頭の結論文で答えまで言い切る、段落末のまとめ直しを置かない、手法の例は途中を省かない、根拠として引く第三者に肩書きを添える、名称の由来の豆知識は書かない、を追加

レシピhash: `aef52788149d`

変更されたファイル:
  - .agent/skills/article-creator/SKILL.md
  - CLAUDE.md
  - prompts/02_polishing.md

## v16 — 2026-09-12

最小限の説明を用語名と同じ向きで締め、用語名の限定語を落とさないルールを追加。Doc化手順をmake_doc_md.py経由に変更(v16)

レシピhash: `98565a4937e0`

変更されたファイル:
  - .agent/skills/article-creator/SKILL.md
  - CLAUDE.md
  - prompts/02_polishing.md

## v15 — 2026-09-05

グロッサリー記事は証拠を最小限にする、反証が効果の前提を覆す独立知見なら3セクション目まで許可、具体例・引用の置き場所は論点の近さで決める、の3点を追加(v15)。行為者-観察者バイアスの最終編集での人力トリムから抽出。

レシピhash: `7fe2c26a0557`

変更されたファイル:
  - CLAUDE.md
  - prompts/01_information_gathering.md
  - prompts/02_polishing.md

## v14 — 2026-09-04

語源・提唱者の対比構造用語向け例外に、当時の課題を裏づける具体的な研究・失敗事例（エピソード）が独立した段落として①の言い換えになるのを塞ぐ条項を追加。ブラインドテスト1回目でこの抜け穴により課題段落が再発したため。2回目の再検証で解消を確認。

レシピhash: `1a46ec573567`

変更されたファイル:
  - CLAUDE.md
  - prompts/02_polishing.md

## v13 — 2026-09-04

対比構造を持つ用語は、語源・提唱者で『当時の課題・狙い』を繰り返さず、帰属と普及経緯の2点に絞れる例外を追加。定義セクションの対比と重複していたため。心理学的効果・法則など対比構造を持たない用語は従来どおり3点必須。

レシピhash: `05fad1a6876f`

変更されたファイル:
  - CLAUDE.md
  - prompts/02_polishing.md

## v12 — 2026-09-04

「答え／回答」を判断対象にした評価表現（答えるための材料が揃っているか、等）も禁止対象に追加。あかねさんの指摘を受けた別セッションでのブラインド再生成テストで、v11ルールだけでは同じ問題が別の言い回しで再発することを確認したため。

レシピhash: `cb5b00bd72c1`

変更されたファイル:
  - prompts/02_polishing.md

## v11 — 2026-09-04

評価語（〜に効く、〜に十分か等）を判断基準なしで使わないルールを追加。あかねさんの指摘（正確性よりイメージしやすさを優先）を反映。

レシピhash: `806391a73b62`

変更されたファイル:
  - prompts/02_polishing.md

## v10 — 2026-09-04

リード文を対比用語は4段落構成(定義→対比→例→つまり)に分け、対比はAIの自問を疑問文で引用、文を短く区切るルールを追加。excerptのOK例も文字数内に修正

レシピhash: `c9c41403167d`

変更されたファイル:
  - prompts/01_information_gathering.md
  - prompts/02_polishing.md

## v9 — 2026-09-04

excerptの語彙具体性・専門用語の言い換え・具体例の粒度・つまり要約・箇条書きの条件付き許可・主語補完・読みやすさ優先の明文化を追加(v9)

レシピhash: `2aae07fd1786`

変更されたファイル:
  - CLAUDE.md
  - prompts/01_information_gathering.md
  - prompts/02_polishing.md

## v8 — 2026-09-02

統計値の密度を難易度に依らず抑制し、既存概念の改良・発展形はベース概念との対比を導入部に含める。見出しの主語省略は一意に推測できる場合に限定。reader-criticの数値評価とtemplate-criticのタイトル形式ルールを実際の生成ルール（日本語のみ）に整合させた

レシピhash: `e2f29ce6fc95`

変更されたファイル:
  - .agent/skills/article-critic/references/reader-critic.md
  - .agent/skills/article-critic/references/template-critic.md
  - prompts/01_information_gathering.md
  - prompts/02_polishing.md

## v7 — 2026-09-01

語源・提唱者のあとに続く内容セクションを効果/実務でどう使われるかの2つに絞るルールを追加(仕組み・原理は定義セクションへ、対比・反論は効果セクションへ統合)。CLAUDE.md/01_information_gathering.md/02_polishing.mdとarticle-criticのtemplate-critic.mdのH2構成順序ルーブリックに反映

レシピhash: `525ad6c873d4`

変更されたファイル:
  - .agent/skills/article-critic/references/template-critic.md
  - CLAUDE.md
  - prompts/01_information_gathering.md
  - prompts/02_polishing.md

## v6 — 2026-09-01

提唱の根拠になった実験(心理学実験など)がある場合、実験の内容(仮説・対象・方法・結果)を提唱者の経歴・動機を語る段落と混ぜず独立した段落/セクションとして書くルールを追加。CLAUDE.md/01_information_gathering.md/02_polishing.mdと、article-criticのtemplate-critic.mdの評価基準に反映

レシピhash: `9cf6c322f97f`

変更されたファイル:
  - .agent/skills/article-critic/references/template-critic.md
  - CLAUDE.md
  - prompts/01_information_gathering.md
  - prompts/02_polishing.md

## v5 — 2026-09-01

article-criticスキルを新規追加。Step5.5/8.5の品質ゲートが自己採点の代用ではなく実体のスキルとして動くようになる（テンプレ準拠/文章スタイル/読み手目線/読みやすさの4軸ルーブリック）

レシピhash: `d93b0cce0791`

変更されたファイル:
  - .agent/skills/article-critic/SKILL.md（レシピに追加）
  - .agent/skills/article-critic/references/readability-critic.md（レシピに追加）
  - .agent/skills/article-critic/references/reader-critic.md（レシピに追加）
  - .agent/skills/article-critic/references/style-critic.md（レシピに追加）
  - .agent/skills/article-critic/references/template-critic.md（レシピに追加）

## v4 — 2026-09-01

実務セクションの4点を重要度順にし、裏づけのない項目は落としてよい形に緩和。article-critic を Step 5.5 / 8.5 の必須ゲートとして SKILL に復帰。reviewed_at は scripts/mark_reviewed.py だけが刻む形に変更。

レシピhash: `89d40f87026e`

変更されたファイル:
  - .agent/skills/article-creator/SKILL.md
  - .agent/skills/article-review/SKILL.md
  - CLAUDE.md
  - prompts/01_information_gathering.md
  - prompts/02_polishing.md

## v3 — 2026-08-24

編集差分からの学習を反映（CAGRへのフィードバック）。①1段落に結論をひとつだけ置き、似た締めの文を連ねない ②語源・提唱者では普及した事実だけでなく、なぜ普及したのかの理由を添える。

レシピhash: `bd2516dfe937`

変更されたファイル:
  - prompts/02_polishing.md

## v2 — 2026-08-24

編集差分からの学習を反映。①セクションをまたいだ内容の繰り返しを止める（実務の具体例は定義と別のタスク種類にする／セクション冒頭の結論文を次文の言い換えにしない）②改名された用語は現行語を優先し、関連用語は日本語のみで本文既出語を重ねない。

レシピhash: `1d507a396a52`

変更されたファイル:
  - prompts/02_polishing.md

## v1 — 2026-08-22

- 2026-08-24 版を据え置いたまま lock を更新（刻印手順に --backfill を使わない注意を追記。執筆の指示は変えていない） — 対象: .agent/skills/article-creator/SKILL.md

- 2026-08-24 版を据え置いたまま lock を更新（スキル説明とStep 10の導入文を更新。執筆の指示は変えていない） — 対象: .agent/skills/article-creator/SKILL.md

- 2026-08-24 版を据え置いたまま lock を更新（Step 10（Doc化と用語DB反映）を追加。執筆の指示は変えていない） — 対象: .agent/skills/article-creator/SKILL.md

- 2026-08-24 版を据え置いたまま lock を更新（Coworkでも刻印コマンドが通るよう REPO_BASH フォールバックを追加（本文の書きぶりは変えていない）） — 対象: .agent/skills/article-creator/SKILL.md

初版。バージョン管理を始めた時点のレシピ（背景・目的／効果の前後対比／実務での使い方を必須化 まで反映済み）。生成時に scripts/stamp_version.py で版を刻む運用をここから開始する。

レシピhash: `cf04c3f72083`

変更されたファイル:
  - .agent/skills/article-creator/SKILL.md（レシピに追加）
  - .agent/skills/article-review/SKILL.md（レシピに追加）
  - CLAUDE.md（レシピに追加）
  - prompts/01_information_gathering.md（レシピに追加）
  - prompts/02_polishing.md（レシピに追加）
  - prompts/03_eyecatch.md（レシピに追加）

