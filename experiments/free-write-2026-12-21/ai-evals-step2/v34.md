---
title: "AI Evals（AI Evaluations）"
english: "AI Evals"
excerpt: "AI機能の答えを決めた基準で採点し、変更のたびに確かめるテスト"
category_id: 369
category_name: "リサーチ・分析・テスト"
category_field: "glossary-category"
slug: "ai-evals"
eyecatch_prompt: "A flat vector illustration on a solid warm cream beige background #F2F0E6. The final file is 1:1, but all critical content must fit within the central 52% vertical band so that nothing is cropped when displayed as a 1.91:1 OGP thumbnail; the top 24% and bottom 24% of the canvas must be left empty as buffer, and at least 12% lateral padding must be kept on each side. Within this safe central band, near the top, the Japanese text 'AI Evals' is displayed in bold, dark charcoal, sans-serif font. Below the text, a simple chat speech bubble on the left passes along a short conveyor of three small test cards toward a minimalist judge figure on the right holding a clipboard, with a row of small check marks and one cross mark beneath the cards, and a circular arrow looping back from the judge to the speech bubble to show the tests being rerun after every change. Compose the scene with breathing room rather than filling the frame. Minimal corporate art style with thick dark charcoal outlines. Simple geometry, high contrast, no shading. Muted blue and grey palette. The illustration block must preserve an exact 16:10 aspect ratio, even though the final file is 1:1."
creator_version: "v34"
recipe_hash: "e85a6a56cd42"
generated_at: "2026-12-20"
edited_by: "gpt-6.1-sol（添削）"
---

## 最小限の説明

AI機能の答えを決めた基準で採点し、変更のたびに確かめるテスト

-- wp分割ライン--

生成AIは、同じ質問でも、毎回少し違う答えを返すことがある。そのため、決まった入力に決まった答えが返るかを見る従来のソフトウェアテストだけでは、品質を十分に確かめられない。

AI Evals（エバルズ、evaluationsの略）は、AIを使った機能にテスト用の質問や依頼を与え、その答えが、あらかじめ決めた合格基準を満たすかを調べるテストである。一度試して終わりではなく、開発チームがAIに前もって書いておく指示文（プロンプト）や、使うAIの種類（モデル）を変えるたびに、同じテストをやり直す。

たとえば、通販サイトの問い合わせ窓口にチャットボットを置くとする。チームは、これまでうまく答えられなかった返品・返金の問い合わせを30件集め、テストに使う。それぞれに「返金の手順を正しく案内したか」「いらだっている客に配慮したか」といった基準を決める。指示文を直すたびに30件すべてを試し、何件が合格したかを確かめる。

## 入力・採点役・くり返しの3つでできている

チャットボットの例では、客から届いた1件の返金の問い合わせ文が「入力」にあたる。この入力と、「返金の手順を正しく案内したか」といった合格基準を組み合わせたものを、テストケースと呼ぶ。

AIの答えが基準を満たしたかを判定する仕組みや人を、採点役（grader）と呼ぶ。採点役には次の3種類があり、それぞれ得意なことが違う。

| 採点役 | 向いていること・弱いところ |
|---|---|
| 自動で判定するプログラム（コード） | 速く、費用が安く、同じ答えには毎回同じ判定を出せる。ただし、言い方は違っても内容は正しい答えを、うまく判定できないことがある |
| 別のAI | 自由に書かれた文章も柔軟に判定できる。ただし、同じ答えでも判定が変わることがある |
| 人（その分野の専門家） | ほかの採点役の判定が正しいかを確かめるときの基準になる。ただし、費用と時間がかかる |

チャットボットの例では、「返金窓口のURLを載せたか」はコードで判定できる。一方、「いらだっている客に配慮したか」は、さまざまな言い方があるため、別のAIか人が判定する。AI開発企業Anthropic¥アンソロピック¥ の解説（2026年）では、別のAIに採点させる場合も、正しく判定できているかを確かめるため、人の採点と比べる必要があるとしている。

また、AIの答えは実行するたびに変わることがある。そのため、同じテストケースを複数回試し、1回だけの結果で判断しないようにする。ここが、1回の実行で答えが合うかを見る従来のテストとの違いである。

チャットボットの例の30件は、直した指示文を利用者に出す前に試す。この点で、公開後に実際の利用者の行動を比べるA/Bテストとも違う。

## 語源・提唱者

AI Evalsの進め方を、開発の現場で働く人たちに教えてきた人物に、Hamel¥ハメル¥ Husain¥フセイン¥ がいる。フセイン氏はShreya¥シュレヤ¥ Shankar¥シャンカー¥ 氏と、エンジニアや製品開発の責任者向けの講座を開き、2025年9月の時点で受講者は2,000人を超えている。

フセイン氏は2024年3月のブログ記事「Your AI Product Needs Evals」で、うまくいかないAI製品には、ほぼ共通して「品質をきちんと確かめる仕組みがない」という根本的な問題があると述べた。

記事で取り上げているのが、Rechat社のAIアシスタントLucyである。できることを増やすにつれて性能が伸びなくなり、1つの失敗を直すと別の失敗が現れる、もぐら叩きのような状態になった。さまざまな例外に対応しようとして、AIへの指示文も長く、扱いにくくなっていた。

## AI Evalsがあると、直したときに壊れた所が分かる

Anthropicの解説によると、こうしたテストがないチームは、利用者から苦情が来てから問題を調べ、同じ問題を手作業で再現して直すことになる。直した後に、ほかの答えが悪くなっていないかをまとめて確かめる手段はない。

テストがあれば、前にできていたことが今もできるかを、変更のたびに確かめられる（回帰テスト）。チャットボットの例で、指示文に「丁寧に謝る」を足したとする。30件を試すと、配慮の基準では合格が増えた一方、謝る文が長くなって返金手順を書き落とした答えも増えた、といった変化が数字で分かる。

同じ解説では、新しいAIモデルが出たときにも差が出るとしている。テストがないチームは確かめるのに数週間かかるが、テストがあるチームは、用意したテストを使って新しいモデルの長所をすぐに確かめられる。

## 失敗の記録を読んで、テストの中身を決める

フセイン氏とシャンカー氏の手引きでは、AI Evalsで最も大事な作業は「エラー分析」だとしている。AIとのやり取りの記録を読み、どのような失敗が起きているかを調べる作業である。

たとえば、すでに提供している、会議の書き起こしを要約する機能を改善するなら、次の順で進める。

- **記録を集める**：利用者の依頼からAIの最終的な答えまでの記録（トレース）を、さまざまな場面から100件集める。少なくとも最初の30件は自分で読む。
- **気づいたことを書く**：1件ずつ、「決まったことが抜けている」「発言者を取り違えた」など、気づいた問題を自由にメモする。
- **失敗を分類する**：メモを整理し、失敗の種類ごとに分ける。
- **テストにする**：よくある失敗から順に、合格・不合格の2択で判定できる基準を作り、テストケースに加える。

手引きでは、自動で確認する仕組みを作ることよりも、失敗の内容を理解することに多くの労力をかけるとしている。フセイン氏は、点数を細かく付けるより、合格・不合格の2択にしたほうが管理しやすいとも述べている。また、答えの良し悪しの判断は、利用者や業務をよく知る専門家1人に任せるよう勧めている。

エラー分析で読む記録の数とは別に、テストそのものは最初から何百件も用意する必要はない。Anthropicの解説では、実際に起きた失敗をもとに、20〜50件の簡単なテストから始めればよいとしている。

AI Evalsのテストは、どの製品にも共通する基準をそのまま使うのではなく、自分たちの製品で実際に起きた失敗の記録をもとに作る。

## 関連用語
- A/Bテスト
- 回帰テスト
- ユーザビリティテスト
