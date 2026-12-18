# 無償のレーダー衛星Sentinel-1、更新したばかりの処理ソフトを前の版4.0.3に一時的に戻す。衛星データで地盤変位や災害データを見る側は、10月下旬の製品をどう扱うか

（note用の下書き。見出し画像は thumbnail.png、図は fig-1.png と fig-2.png を使う）

欧州の地球観測計画コペルニクスのレーダー衛星 Sentinel-1 で、観測データを製品に仕上げる処理ソフトが、前の版の 4.0.3 に一時的に戻されました[1][2]。衛星の運用状況を知らせる公式ページには2026年10月29日付で[2]、データの配布元であるコペルニクス・データ・スペース・エコシステムには10月30日付で、知らせが出ています[1]。理由は「品質の問題」とされています[1]。新しい版の 4.1.1 が運用に入ったのは10月21日でした[3]。更新から8日以内に、元の版へ戻したことになります。

Sentinel-1 は、無償で公開されているレーダー衛星で[6]、地盤変位の監視や浸水の範囲の把握に広く使われています。このサイトでは10月22日の時事解説で、「10月21日の前後で、結果に段差が出ていないかを確かめる」ことを勧めました。今回の知らせで、確かめる境目が1つ増えました。

同じ時期に、データの欠けと配信の遅れの知らせも出ています[4][5]。10月下旬から11月初めの Sentinel-1 のデータを受け取る側が、何を確かめればよいかを整理します。

（ここに fig-1.png）

## 何が書かれているか

**処理ソフトを 4.0.3 に戻した。理由は品質の問題です。** 知らせは短く、「Sentinel-1 の処理ソフトを、前の版の 4.0.3 に一時的に戻した」「理由は、品質の注意書きの422番と423番で報告された品質の問題」という内容です[1]。品質の注意書き（quality disclaimer）は、Sentinel-1 の製品の品質を見ている組織（SAR-MPC）が出すもので、対象の衛星と期間、状態が1件ごとに載ります[7]。問題の中身、対象になる製品の範囲、戻した日時は、知らせの本文には書かれていません[1][2]。新しい版が動き出したら、あらためて知らせるとしています[1]。

**4.1.1 で作られた製品があるのは、10月21日から、遅くとも10月29日までです。** 4.1.1 は10月21日に運用に入り、製品の付属情報に版の番号が記録されます[3]。戻したという知らせは10月29日付です[2]。この間に 4.1.1 で作られた製品を、あとで作り直すかどうかは書かれていません[1]。

**同じ時期に、データの欠けと配信の遅れも起きています。** Sentinel-1D では、衛星の不具合で10月28日から29日のデータが取り戻せなくなりました[4]。10月26日から27日の欠け[8]に続く、1週間で2回目です。また、11月1日の世界時10時46分ごろ（日本時間の19時46分ごろ）から、Sentinel-1、Sentinel-2、Sentinel-3 のデータの配信に遅れが出ています[5]。影響を受けるのは撮ったデータの一部で、原因は調査中です[5]。11月3日付の知らせには、復旧したとは書かれていません[5]。

## 発注する側にとっての意味

**版の境目が、1つから2つになりました。** 地盤変位の監視は、同じ場所を繰り返し撮った画像を長く並べて、傾向を見ます。10月21日に 4.0.3 から 4.1.1 へ[3]、10月29日までに 4.1.1 から 4.0.3 へ[1][2]と、短い間に製品の作り方が2回変わりました。10月下旬の画像が時系列に入るなら、その画像がどちらの版で作られたかを、事業者に確かめる材料になります。版の番号は、製品の付属情報で分かります[3]。

**「品質の問題」が自分の成果に関係するかは、まだ言えません。** 知らせには、問題の中身も、どの製品が対象かも書かれていません[1]。関係があるとも、ないとも言えない段階です。「影響はありません」という説明を受けたときは、注意書きの422番と423番[1]を読んだうえでの説明かを聞く価値があります。

**欠けと遅れは、分けて確かめます。** Sentinel-1D の10月26〜27日の分[8]と28〜29日の分[4]は、どちらも「取り戻せない損失」と書かれています。あとから埋まることはありません。一方、11月1日からの知らせは、データの公開が遅れているという内容で、データが失われたとは書かれていません[5]。災害時の浸水の把握のように、届く早さを当てにする使い方では、遅れがそのまま成果の納期に響きます。

（ここに fig-2.png）

## 変わらないこと

- **無償で使えることと、衛星の撮り方は変わりません。** 戻されたのは、地上でデータを製品に仕上げる処理ソフトです[1]。Sentinel のデータが無償で公開されていること[6]は、今回の知らせで変わっていません
- **問題の中身と、作り直しの有無は書かれていません。** 知らせの本文から分かるのは、戻した版の番号と、理由が品質の問題であることだけです[1]
- **今の版は、一時的なものです。** 知らせは「一時的に」戻したとし、新しい版が動き出したら知らせるとしています[1]。版がもう一度変わると読めますが、時期は書かれていません[1]
- **使った画像を確かめる仕事は、受け取る側に残ります。** どの衛星の、いつの画像を、どの版で処理したものかは、事業者に一覧を出してもらえば確かめられます

## 今、できること

1. 継続中の地盤変位の監視があれば、事業者に「10月21日から29日に作られた Sentinel-1 の製品を使っているか。使っていれば、処理ソフトの版は 4.1.1 と 4.0.3 のどちらか」を聞く
2. 成果の報告書に、使った画像の「衛星名、撮影日、処理ソフトの版」の一覧を付けてもらう。10月26日から29日の Sentinel-1D の欠けが対象地に当たっていたかも、この一覧で分かる
3. 届く早さを当てにする業務（災害時の浸水の把握など）では、11月1日以降の画像が届くまでにかかった時間を事業者に確かめ、遅れたときの代わりの手段を決めておく

処理ソフトの更新と、Sentinel-1D のデータの欠けは、過去の時事解説で扱っています。成果物の品質の確かめ方は、本編で詳しく書いています。

→ 時事解説：無償のレーダー衛星Sentinel-1、処理ソフトが4.1.1に更新 https://spacify-jp.github.io/eisei-kouza/news/2026-10-22-sentinel1-baseline.html

→ 時事解説：無償のレーダー衛星Sentinel-1D、10月26〜27日の観測データが取り戻せず https://spacify-jp.github.io/eisei-kouza/news/2026-10-30-sentinel1d-outage.html

→ 本編：成果物の品質確認と、顧客への説明 https://spacify-jp.github.io/eisei-kouza/learn/survey/survey-quality-explain.html

## 出典

1. Copernicus Data Space Ecosystem「Temporary rollback of the Sentinel-1 processor」（2026年10月30日） https://dataspace.copernicus.eu/news/2026-10-30-temporary-rollback-sentinel-1-processor
2. Copernicus Sentinel Operations Dashboard「News & Announcements」（2026年10月28日、29日、11月1日の掲載分） https://operations.dashboard.copernicus.eu/newsList.html
3. Copernicus Data Space Ecosystem「Copernicus Sentinel-1 L1 and L2 Products: New Processing Baseline」（2026年10月22日） https://dataspace.copernicus.eu/news/2026-10-22-copernicus-sentinel-1-l1-and-l2-products-new-processing-baseline
4. Copernicus Data Space Ecosystem「Copernicus Sentinel-1D Data Unavailability on 28 October 2026」（2026年10月30日） https://dataspace.copernicus.eu/news/2026-10-30-copernicus-sentinel-1d-data-unavailability-28-october-2026
5. Copernicus Data Space Ecosystem「Delay in publication of Sentinel-1, Sentinel-2 and Sentinel-3 data on 01-11-2026」（2026年11月3日） https://dataspace.copernicus.eu/news/2026-11-3-delay-publication-sentinel-1-sentinel-2-and-sentinel-3-data-01-11-2026
6. ESA「Time to say goodbye to Sentinel-1A」 https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-1/Time_to_say_goodbye_to_Sentinel-1A
7. Sentinel-1 MPC「Quality Disclaimers」 https://sar-mpc.eu/disclaimers/
8. Copernicus Data Space Ecosystem「Copernicus Sentinel-1D Data Unavailability on 26 October 2026」（2026年10月27日、更新あり） https://dataspace.copernicus.eu/news/2026-10-27-copernicus-sentinel-1d-data-unavailability-26-october-2026
