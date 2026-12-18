# 無償のレーダー衛星Sentinel-1D、10月26〜27日の観測データが取り戻せず。衛星データで地盤変位や災害データを見る側は、欠けた日をどう扱うか

（note用の下書き。見出し画像は thumbnail.png、図は fig-1.png と fig-2.png を使う）

欧州の地球観測計画コペルニクスのレーダー衛星 Sentinel-1D で、2026年10月26日から衛星の不具合が起き、観測データが届かない状態になりました[1]。データの配布元であるコペルニクス・データ・スペース・エコシステムが10月27日に知らせ、その後の更新で、10月26日から27日にかけて影響があり、この間のデータは取り戻せない（unrecoverable）と書いています[1]。原因は書かれていません[1]。

Sentinel-1 は、無償で使えるレーダー衛星として、地盤変位の監視や浸水の範囲の把握に広く使われています。2026年6月29日に先代の Sentinel-1A が運用を終え、現在の体制は Sentinel-1C と 1D の2機です[2]。2機のうち1機が止まると、その期間の観測は1機分だけになります。取り戻せないデータの欠けは、2026年5月29日にも起きていて、今回が今年2回目です[3]。

無償の衛星は「撮って」と頼めない代わりに、決まった周期で撮り続けることが価値です。その周期に穴が開いたとき、成果を受け取る側は何を確かめればよいかを整理します。

（ここに fig-1.png）

## 何が書かれているか

**10月26日から27日にかけて、データが取り戻せない欠けが出ました。** 10月27日の知らせは、「衛星の不具合が10月26日から Sentinel-1D の運用に影響し、データが一時的に使えない。復旧作業中」という内容でした[1]。その後の更新で、影響の期間は10月26日から27日、結果は「取り戻せないデータの損失」とされました[1]。欠けた具体的な範囲（どの軌道、どの地域）は、別の公開ページ「Sentinel Operations Dashboard」のイベント欄に、不具合の翌営業日に載せるとしています[1]。

**今の Sentinel-1 は、1Cと1Dの2機です。** Sentinel-1D は2025年11月4日に打ち上げられた、第1世代4機の最後の1機です[5]。2026年4月17日に利用者へのデータ提供が始まり、しばらく1A・1C・1Dの3機で運用したあと、6月29日に1Aの運用が終わりました[2]。2機の配置は、以前の1A・1Bの体制とわずかに違い、6日ごとの観測の日取りが1日ずれています[2]。

**1機あたりの周期は12日、2機で6日です。** Sentinel-1 の各衛星は12日で同じ軌道に戻り、陸域の標準モード（IW）で全陸域を12日に1回撮ります[4]。2機そろうと、赤道上で6日に1回になります[4]。

**取り戻せない欠けは、今年2回目です。** 2026年5月29日にも、衛星の不具合で Sentinel-1D のデータに取り戻せない損失がありました[3]。このときも原因の説明はありません[3]。

## 発注する側にとっての意味

**地盤変位の時系列に、穴が開いた可能性があります。** 干渉SAR（同じ場所を繰り返し撮ったレーダー画像を重ねて、地面のわずかな動きを求める手法）は、6日または12日おきの画像を長く並べて傾向を見ます[4]。10月26日から27日に予定されていた Sentinel-1D の観測が自分の対象地を含んでいれば、その日の分は時系列から抜けます。次の観測までの間隔が、いつもより長くなります。発注している監視の業務があれば、対象地がこの期間の観測に当たっていたかを、事業者に確かめる材料になります。

**災害時の「無償の衛星が撮ってくれる」は、前提にしない方が安全です。** 10月26日から27日の間に[1]、日本のどこかで浸水や斜面の崩れがあったとすれば、Sentinel-1D のその日の観測は使えなかったことになります。無償の衛星は、こちらの都合で撮ってもらえません。欠ける日もある、という前提で、だいち2号の緊急観測や有償の衛星など、代わりの手段を決めておく必要があります。

**「どの衛星の、いつの画像か」が、成果の説明の一部になります。** 2機の配置が1A・1Bの時代と1日ずれていること[2]、2機のうちの1機が止まる日があること[1][3]を考えると、成果の報告書に「使った画像の衛星名と撮影日の一覧」を付けてもらう意味が増しました。一覧があれば、欠けた日があるかどうかを、受け取る側でも確かめられます。

**10月28日にも、使えない状態が報告されています。** 欧州宇宙機関（ESA）の協力地上局のお知らせに、10月28日20時42分（世界時）から Sentinel-1D の製品が使えない可能性がある、と10月29日付で載っています[6]。原因も復旧の見通しも書かれていません[6]。続報が出るまでは、10月下旬の Sentinel-1D のデータは「欠けているかもしれない」ものとして扱うのが安全です。

（ここに fig-2.png）

## 変わらないこと

- **Sentinel-1 のデータが無償で使えることは変わりません。** 止まったのは1Dの運用の一部で、今回の知らせは1Dについてだけ書かれています[1]。1Cについての記述はありません
- **原因は公表されていません。** 10月の知らせにも5月の知らせにも、不具合の中身は書かれていません[1][3]。今後の見通しを、発表から読み取ることはできません
- **欠けた範囲を確かめる仕事は、使う側に残ります。** 影響の詳細は Sentinel Operations Dashboard に載るとされています[1]。自分の対象地が当たっていたかは、そこか、受け取った画像の一覧で確かめます
- **1機の周期は12日のままです。** 2機で6日になる仕組みは、2機とも動いていることが前提です[4]。片方が止まれば、その期間は12日おきに戻ります

## 今、できること

1. 継続中の地盤変位の監視があれば、事業者に「2026年10月26日から27日（および28日以降）の Sentinel-1D の観測が、対象地の時系列に含まれる予定だったか」を聞く。含まれていれば、その欠けを報告書にどう書くかを決めてもらう
2. 衛星データの成果を受け取る仕様書に、「使った画像の衛星名と撮影日の一覧」と「観測が欠けたときの扱い（間隔を空けるか、別の衛星で補うか、報告だけにするか）」を書く項目を足す
3. 災害対応の手順で、無償の衛星の観測が使えない場合の代わり（だいち2号の緊急観測、有償の衛星、航空機）を誰がいつ判断するかを決めておく

光学とレーダーの違い、無償の衛星の周期と細かさ、地盤変位の広域監視の事例は、本編と過去の記事で書いています。

→ 本編：光学とSARの違い、解像度と観測頻度 https://spacify-jp.github.io/eisei-kouza/learn/common/common-optical-sar.html

→ ユースケース集：地盤沈下の監視を、測量と衛星の組み合わせに変える https://spacify-jp.github.io/eisei-kouza/casebook/subsidence-wide-area.html

→ 時事解説：無償のレーダー衛星Sentinel-1、処理ソフトが4.1.1に更新 https://spacify-jp.github.io/eisei-kouza/news/2026-10-22-sentinel1-baseline.html

→ 時事解説：災害時に衛星データを無償で集める「国際災害チャータ」が国際賞を受賞 https://spacify-jp.github.io/eisei-kouza/news/2026-10-28-disaster-charter-award.html

## 出典

1. Copernicus Data Space Ecosystem「Copernicus Sentinel-1D Data Unavailability on 26 October 2026」（2026年10月27日、更新あり） https://dataspace.copernicus.eu/news/2026-10-27-copernicus-sentinel-1d-data-unavailability-26-october-2026
2. Copernicus Data Space Ecosystem「Sentinel-1 orbital reconfiguration dates」（2026年5月28日） https://dataspace.copernicus.eu/news/2026-5-28-sentinel-1-orbital-reconfiguration-dates
3. Copernicus Data Space Ecosystem「Copernicus Sentinel-1D Data Unavailability on 29 May 2026」（2026年6月1日） https://dataspace.copernicus.eu/news/2026-6-1-copernicus-sentinel-1d-data-unavailability-29-may-2026
4. ESA「Sentinel-1 SAR User Guide: Revisit and Coverage」 https://sentinel.esa.int/web/sentinel/user-guides/Sentinel-1-sar/revisit-and-coverage
5. ESA「ESOC shines with Sentinel-1D operations」 https://www.esa.int/Enabling_Support/Operations/Ground_Systems_Engineering/ESOC_shines_with_Sentinel-1D_operations
6. ESA Collaborative Ground Segment（COL-DHS）「Sentinel-1D: possible satellite unavailability」（2026年10月29日） https://collgs.esa.int/sentinel-1d-possible-satellite-unavailability/
