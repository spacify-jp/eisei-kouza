# 米国とインドの無償LバンドSAR衛星NISAR、正式版の衛星データ提供を11月6日に開始。だいち2号が保守中の今、地盤変位やインフラ監視を発注する側は、無料のレーダー衛星をどう位置づけるか

（note用の下書き。見出し画像は thumbnail.png、図は fig-1.png と fig-2.png を使う）

米国航空宇宙局（NASA）とインド宇宙研究機関（ISRO）が共同で運用するレーダー衛星 NISAR で、正式版（VALIDATED）の衛星データの提供が2026年11月6日に始まりました[1][2]。対象は、レベル0からレベル2までのLバンドの製品で、2026年10月21日以降の観測が正式版として作られます[2]。それまでの製品は「暫定版（PROVISIONAL）」で、2026年6月17日から10月23日までの観測を、7月20日から公開していました[2][8]。

NISAR は2025年7月30日に打ち上げられた衛星で、同じ場所を12日ごとに観測し、データと製品は無償で公開されています[4]。使うレーダーの波長は L バンドの24cmで[4]、一度に撮れる幅は約240kmです[6]。日本の地盤変動の監視に使われてきた「だいち2号」「だいち4号」と同じ L バンドです[9]。だいち2号は10月18日から11月15日まで保守のための運用に入り、通常の観測を止めています[10]。

正式版の提供に先立ち、暫定版の製品の作成は10月23日から11月6日まで止まっていました[3]。理由はソフトウェアの更新で、11月6日以降に、溜まった分も含めて処理を再開するとされています[3]。この記事では、無償のLバンドSARが「正式版」になったことで何が決まり、何がまだ決まっていないかを整理します。

（ここに fig-1.png）

## 何が書かれているか

**正式版は、10月21日以降の観測から。それより前は、2027年に作り直します。** 正式版の製品は、処理ソフトの版（CRID）が P05036 で作られます[1][2]。10月21日より前に撮ったデータは、2027年に正式版の処理で作り直され、保管庫にある古い版と置き換わる予定です[2]。暫定版の処理ソフトの版は P05023 でした[2]。つまり、同じ場所の時系列を組むと、10月21日の前後で製品の作り方が変わります。

**無償で、解析済みの製品まで手に入ります。** レベル2の製品は地図に重ねられる形になっており、地表の動きの測定を目的とした「干渉図（GUNW）」や、後方散乱の強さをまとめた「GCOV」があります[5]。干渉図の値の間隔は80m（折り畳んだ状態では20m）、GCOVは10m、20m、80mのいずれかです[5]。レベル0と1は SAR の専門家向けで、レベル2と3が「解析の準備ができた」製品と位置づけられています[5]。

**まだ残る「既知の問題」があり、土壌水分の正式版はまだです。** 公開元の案内には、試験版と暫定版で見つかった問題の多くは解決したが、正式版にも既知の問題が残る、と書かれています[2]。レベル3の土壌水分（SME2）の正式版はまだ提供されていません[2]。暫定版の既知の問題としては、高緯度での電離層の影響による位置のずれ、電波干渉の取り残し、データの欠けによる製品の不完全さ（製品の1〜2%）などが挙げられていました[7]。

## 発注する側にとっての意味

**Lバンドの選択肢が、国の衛星だけではなくなります。** 日本で地盤変動の監視に使われてきたLバンドは、だいち2号（回帰日数14日）と、だいち4号（同14日）でした[9]。NISAR は12日ごとに同じ場所を観測し[4]、ほぼ全ての陸域を2025年8月から継続して撮っています[2]。無償で、地図に重ねられる干渉図まで公開されるので[5]、「まずLバンドで広く見てみる」ことの費用の壁が下がります。ただし、だいち2号の保守中の代わりになるかは、別の話です。正式版の提供が始まったのは11月6日で[1]、既知の問題も残っています[2]。

**無償の干渉図は、広域の目安に向き、個別の構造物には向きません。** 干渉図の値は80m間隔です[5]。市街地や平野の地盤沈下の広がりを面で捉える目安にはなりますが、1つの橋や堤防の中の違いは、この間隔では読めません。構造物の監視には、分解能の高い有償の SAR や、現地の計測が引き続き要ります。

**版の記録が、成果の説明に欠かせなくなります。** 10月21日より前の観測は2027年に作り直され、古い版と置き換わります[2]。暫定版で作った成果は、あとから同じ場所を見直すと、値が変わる可能性があります。事業者から成果を受け取るときは、使った製品の版（P05023 か P05036 か）を書いてもらう必要があります。

（ここに fig-2.png）

## 変わらないこと

- **無償でも、確かめる仕事は受け取る側に残ります。** 正式版にも既知の問題が残る、と公開元が書いています[2]。暫定版では、試験版と混ぜて解析しないよう注意が書かれていました[7]
- **10月23日から11月6日の製品は、これから揃います。** 製品の作成が止まっていた間の分は、11月6日以降に処理が再開され、数日で追いつくとされています[3]。この期間の観測が正式版で作られるかは、「10月21日以降の観測は正式版」という案内から読めますが[2]、個別の製品で確かめる必要があります
- **土壌水分は、正式版になっていません。** 農業で関心の高いレベル3の土壌水分は、正式版の提供が始まっていません[2]
- **衛星の仕様は変わりません。** 変わったのは地上の処理ソフトと製品の位置づけです。観測の間隔（12日）や波長（24cm）は、打ち上げ時のままです[4]

## 今、できること

1. 地盤変位の監視を発注している側は、事業者に「Lバンドはだいち2号・4号か、NISAR か。NISAR なら製品の版は P05023 か P05036 か」を聞く。10月21日の前後で版が変わるため[2]
2. 自治体やインフラ管理者は、対象地域の NISAR の正式版の干渉図（GUNW）が公開されているかを、配布元の ASF で確かめる[2][5]。無償で見られる範囲が分かれば、有償の高分解能 SAR や現地計測との分担を考える材料になる
3. 暫定版で作った成果には「暫定版（P05023）で作成」と明記してもらい、2027年の作り直し[2]のあとに見直す対象を決めておく

地盤沈下を面で把握し、水準測量と組み合わせる方法は本編で、だいち2号の保守運用は過去の時事解説で扱っています。

→ 本編：衛星データで地盤沈下を面で把握する https://spacify-jp.github.io/eisei-kouza/learn/survey/survey-subsidence.html

→ 時事解説：レーダー衛星「だいち2号」が10月18日から約1か月のメンテナンス運用 https://spacify-jp.github.io/eisei-kouza/news/2026-10-27-alos2-maintenance-scenario.html

## 出典

1. NASA Earthdata「NISAR validated L-band data products are now available」（2026年11月7日） https://www.earthdata.nasa.gov/data/alerts-outages/nisar-validated-l-band-data-products-now-available
2. Alaska Satellite Facility「Available NISAR Data」（NISAR Data User Guide） https://nisar-docs.asf.alaska.edu/availability-overview/
3. NASA Earthdata「NISAR Provisional Data Production Paused Oct. 23 - Nov. 6, 2026」（2026年10月30日、11月7日更新） https://www.earthdata.nasa.gov/data/alerts-outages/nisar-provisional-data-production-paused-oct.-23-nov.-9-2026
4. NASA Science「NISAR Mission Overview」 https://science.nasa.gov/mission/nisar/mission-overview/
5. Alaska Satellite Facility「NISAR Data Products」（NISAR Data User Guide） https://nisar-docs.asf.alaska.edu/products-overview/
6. Alaska Satellite Facility「About NISAR」（NISAR Data User Guide） https://nisar-docs.asf.alaska.edu/nisar-intro
7. Alaska Satellite Facility「Provisional Products」（NISAR Data User Guide、2026年7月30日更新） https://nisar-docs.asf.alaska.edu/provisional-known-issues/
8. NASA Earthdata「NISAR L-Band Data Now Publicly Available」（2026年7月21日） https://www.earthdata.nasa.gov/data/alerts-outages/nisar-l-band-data-now-publicly-available
9. 国土地理院「SAR衛星」 https://www.gsi.go.jp/uchusokuchi/sar_satellite.html
10. JAXA 地球観測研究センター「ALOS-2 メンテナンス運用期間中の観測画像について」（2026年10月15日） https://www.eorc.jaxa.jp/ALOS/jp/alos-2/pdf/Notice_Regarding_ALOS-2_Observation_Images_During_Maintenance_Operations_jp.pdf
