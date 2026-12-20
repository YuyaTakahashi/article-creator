---
title: "層正規化"
english: "Layer Normalization"
excerpt: "AIの学習で、見本1つごとに層の値の平均と散らばりをそろえる仕組み"
category_id: 562
category_name: "AI"
category_field: "glossary-category"
slug: "layer-normalization"
eyecatch_prompt: "A flat vector illustration on a solid warm cream beige background #F2F0E6. The final file is 1:1, but all critical content must fit within the central 52% vertical band so that nothing is cropped when displayed as a 1.91:1 OGP thumbnail; the top 24% and bottom 24% of the canvas must be left empty as buffer, and at least 12% lateral padding must be kept on each side. Within this safe central band, near the top, the Japanese text '層正規化' is displayed in bold, dark charcoal, sans-serif font. Below the text, on the left a single vertical column of four circles stands for one layer, the circles drawn as bars of very uneven heights from short to very tall; a thick arrow points right to an identical column of four circles whose bars now sit in a narrow, evenly spread band around a thin horizontal center line, so the values of one layer have been shifted and scaled to the same range; a single small document card above the left column shows that only one example is being processed. Compose the scene with breathing room rather than filling the frame. Minimal corporate art style with thick dark charcoal outlines. Simple geometry, high contrast, no shading. Muted blue and grey palette. The illustration block must preserve an exact 16:10 aspect ratio, even though the final file is 1:1."
creator_version: "v26"
recipe_hash: "0106aaa70d50"
generated_at: "2026-11-06"
---

## 最小限の説明

AIの学習で、見本1つごとに層の値の平均と散らばりをそろえる仕組み

-- wp分割ライン--

AIは、大量の見本を使って学ぶ。その学習に使われるニューラルネットワークは、情報を処理する部品（ニューロン）を「層」にまとめ、最初の層から最後の層へ値を受け渡す。層正規化（Layer Normalization）とは、見本1つごとに層の値の平均と散らばりを求めて値をそろえ、ほかの見本を待たずに学習を速く安定させる手法である。

たとえば、文章を1語ずつ読み進めるAIが、文を1つ受け取るたびに学習する場面を考える。ある文を読んだとき、ある層の4つのニューロンが 2, 4, 6, 8 という値を出したとする。層正規化は、この4つの値だけから平均と散らばりを求め、値を0の前後にそろえてから次の層へ渡す。

先に提案されたバッチ正規化は、複数の見本を束ねた「ミニバッチ」を使い、同じニューロンが見本ごとに出した値から平均を求める。層正規化は、平均を取る相手を、ほかの見本から同じ層のほかのニューロンへ替えた。

## 1つの文の中だけで値をそろえる

冒頭の例では、4つの値 2, 4, 6, 8 の平均は5である。散らばりの目安になる標準偏差は、平均との差（−3, −1, 1, 3）を二乗して平均した5の平方根で、約2.24になる。各値から平均を引いて標準偏差で割ると、−1.34, −0.45, 0.45, 1.34 になる。そのあと、ニューロンごとに学習で調整される「掛ける値」と「足す値」を当てて、そろえた値の幅と位置を整える。

次の文で、同じ4つのニューロンが10倍の 20, 40, 60, 80 を出したとする。平均は50、標準偏差は約22.4になり、そろえたあとの値は同じ −1.34, −0.45, 0.45, 1.34 になる。1語ずつ読み進めるAIでは、層に入る値の大きさが語を読むたびに膨らむか縮む傾向があり、学習で重みを直すための値（勾配）が大きくなりすぎたり消えたりする。層正規化を入れると、層の値がまとめて何倍になっても次の層が受け取る値は変わらないので、読み進めるあいだの値の動きがずっと安定する。

バッチ正規化では、ミニバッチに入ったほかの文が無いと平均が求められない。文の長さが文ごとに違うと、何語目かごとに別の平均を持つ必要があり、学習で見たどの文より長い文が来ると困る。層正規化は、いま読んでいる語の時点で、その層に入った値だけで決まるので、この問題が起きない。学習中もAIを使うときも、同じ計算をする。

## 語源・提唱者

トロント大学のJimmy¥ジミー¥ Lei¥レイ¥ Ba¥バー¥、Jamie¥ジェイミー¥ Ryan¥ライアン¥ Kiros¥キロス¥、Geoffrey¥ジェフリー¥ E.¥イー¥ Hinton¥ヒントン¥ の3名は、2016年の論文で層正規化を示した。当時、最先端の深いニューラルネットワークは、学習に何日もかかることが多かった。学習時間を縮める方法として、値を正規化するバッチ正規化が提案されていた。

ただしバッチ正規化は、効果がミニバッチの大きさに左右され、文のように長さが変わる入力を順に読むネットワークへの当て方がはっきりしなかった。見本を1つずつ学ぶオンライン学習や、ミニバッチを小さくせざるを得ない大きなモデルには使えなかった。バー氏らは、平均と散らばりを同じ層のニューロンから求めることで、ミニバッチの大きさの制約を外した。

## 長い文と小さな束で効く

バー氏らは、順に読むネットワークを中心に6つの課題で、層正規化を入れた場合と入れない場合を比べた。次の課題で、学習が速く進んだ。

- **手書き文字の生成**：1行の長さが平均およそ700、ミニバッチが8という条件で、入れないモデルと同程度の成績に、ずっと速く達した
- **手書き数字の画像の生成**：入れないモデルのほぼ2倍の速さで、学習が落ち着く点に達した
- **手書き数字の分類**：ミニバッチを128と4にして比べ、ミニバッチの大きさに左右されにくく、全層にバッチ正規化を入れたものより速く学習が進んだ

バー氏らは、最も効果が大きかったのは順に読むネットワークで、とくに読む列が長く、ミニバッチが小さいときだったとまとめている。冒頭の、1文ずつ学ぶAIはミニバッチの大きさが1の場面にあたり、層正規化はこの場面でも使える。

一方、画像を扱う畳み込みニューラルネットワークの予備実験では、層正規化は正規化しない場合より速く学習したが、バッチ正規化のほうが成績が良かった。画像の端に近い部分を受け持つニューロンはめったに反応せず、同じ層のほかのニューロンと値の傾向が大きく違うためだと、バー氏らは説明している。

## 対話AIでは置く位置も選ぶ

文章を読んだり訳したりするAIで最もよく使われる作りの一つが、トランスフォーマーである。2017年の原論文は、内側の各処理を残差接続（処理の前の入力を処理の結果に足す仕組み）で囲み、その直後に層正規化を置いた。

その後の言語モデル（言葉を扱うAI）は、層正規化を置く位置を変えた。GPT-2は、層正規化を各処理の入口側へ移した。LLaMAの論文も、学習を安定させるため、各処理の出力ではなく入力を正規化したと書いている。

Ruibin¥ルイビン¥ Xiong¥ション¥ 氏らの2020年の研究によると、元のトランスフォーマーのように処理の後ろに置く形では、学習の初めに助走の段階がふつう必要になる。助走とは、一度に直す量（学習率）を少しずつ上げていく期間で、学習を遅くし、調整する設定を増やす。処理の入口側に置く形では、助走なしでも同程度の結果に、ずっと短い学習時間で達した。

LLaMAは、層正規化の計算そのものも、2019年に提案されたRMSNormという変形に替えている。RMSNormは、層正規化から平均を引く処理を省いたものである。提案者のBiao¥ビャオ¥ Zhang¥チャン¥ 氏とRico¥リコ¥ Sennrich¥ゼンリッヒ¥ 氏は、平均を引く処理は無くてもよいという仮説に立ち、層正規化と同程度の性能のまま、実行時間を7〜64%減らしたと報告した。

## 関連用語

- バッチ正規化
- 残差接続
- 勾配消失・勾配爆発
- トランスフォーマー
- 再帰型ニューラルネットワーク
