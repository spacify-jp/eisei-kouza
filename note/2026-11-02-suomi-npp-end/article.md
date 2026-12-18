# 米国の衛星Suomi NPP、11月2日にデータ配信を終了。無料の火点情報FIRMSや夜間光の衛星データを使う自治体・森林・漁業の側は、何を切り替えるか

（note用の下書き。見出し画像は thumbnail.png、図は fig-1.png と fig-2.png を使う）

米国海洋大気庁（NOAA）が、2011年10月28日に打ち上げた地球観測衛星 Suomi NPP について、利用者へのデータ配信を2026年11月2日13時（世界時）に終えると知らせています[1][3]。配信が止まるのは、熱赤外や夜間の光を撮るセンサー VIIRS を含む5つの観測装置のデータです[1][3]。衛星そのものは、12月1日から高度を段階的に下げ、南太平洋の上空で大気圏に再突入させる予定です[1]。

（ここに ban-sdb-quiz.png｜https://satellite-to-decision.com/learn/?utm_source=note&utm_medium=article&utm_campaign=2026-11-02-suomi-npp-end&utm_content=top#quiz）

この衛星のデータは、日本でも身近な所で使われています。NASAが無料で公開する火点情報 FIRMS は、林野火災の延焼の範囲を初動でつかむ災害データとして使われてきました。夜間の光から漁船の分布を見る使い方も、同じ衛星のセンサーが元です。NASAは10月27日に、FIRMSの利用者に向けて、11月2日までに済ませる設定の変更を具体的に示しました[2]。衛星データの成果を受け取る側が、何を切り替え、何を確かめればよいかを整理します。

（ここに fig-1.png）

## 何が書かれているか

**止まるのは「新しいデータ」で、過去のデータは残ります。** NOAAの知らせでは、2026年11月2日13時（世界時）以降、Suomi NPP のデータは利用者に届かなくなり、復旧の予定はありません[1]。当初は11月1日の予定でしたが、日曜日に当たるため1日ずれました[1]。NASAのFIRMSも同じ時刻に Suomi NPP のデータの生成と配信を止めます[2]。一方で、火点の過去のデータは引き続き使えるとしています[2]。FIRMSでは、11月2日より前の Suomi NPP の製品に、その旨の表示が付く予定です[2]。

**後継は NOAA-21 と NOAA-20 です。** NOAAは、利用者に NOAA-21（主）と NOAA-20（副）のデータへ移るよう求めています[1]。2機は Suomi NPP と同じ VIIRS を積み、火点の画素の大きさは同じ375mです[2]。軌道面も同じで、Suomi NPP とはおよそ50分の間隔で地球を回っています[2]。FIRMSでは、2機の火点情報と画像はすでに公開されています[2]。

**火点以外にも、止まる製品があります。** FIRMSで止まるのは、Suomi NPP の火点のほか、日中の画像、夜間の光の画像（Black Marble）、焼けた範囲のデータ、大気のエアロゾルの指標です[2]。焼けた範囲のデータは、NOAA-20（場合により NOAA-21）で続ける計画を作っている段階で、時期は書かれていません[2]。

**設定の変更が3つ示されています。** 地図の表示で Suomi NPP を選んでいる場合は NOAA-20 か NOAA-21 に変える。火点のメール通知が Suomi NPP だけに紐づいている場合は、NOAA-20 と NOAA-21 を足す。自動で取り込む仕組み（API、WMS、CSV）では、衛星を指定する値を `VIIRS_SNPP_NRT` から `VIIRS_NOAA20_NRT` または `VIIRS_NOAA21_NRT` に変える、の3つです[2]。

## 発注する側にとっての意味

**林野火災の初動で火点を使う自治体・消防・損害保険は、11月2日までが期限です。** 設定を変えないままだと、Suomi NPP の火点が更新されず、火点の地図が止まって見える恐れがあります。NOAA-20 と NOAA-21 の2機の火点はすでに公開されているので[2]、観測が途切れるわけではありません。ただし、Suomi NPP の分の観測はなくなり、残る2機の通過の時刻は Suomi NPP と約50分ずれます[2]。「何時の観測か」を見て判断する手順があれば、時刻の前提を見直す必要があります。

**夜間の光を使う漁業・水産の業務は、データの出どころを確かめる場面です。** 漁船の分布を夜間の光から見る使い方は、VIIRS の夜間可視のセンサーが元です。FIRMSでは Suomi NPP の夜間の光の画像は止まり、NOAA-20 のものが公開されています[2]。事業者から夜間の光の解析を受け取っている場合、「どの衛星のデータで作っているか」「11月2日以降は何に切り替えるか」を聞く材料になります。

**長い時系列は、2011年から2026年の記録として残ります。** Suomi NPP は2011年の打ち上げから15年分の観測を積み上げてきました[3]。過去の火点のデータは残るので[2]、過去の火災の振り返りや、年ごとの比較には使えます。11月2日以降の分は別の衛星になるため、長い期間を比べる成果では「どの年からどの衛星か」を報告書に書いてもらうと、あとで確かめられます。

（ここに fig-2.png）

## 変わらないこと

- **火点情報は無料のままです。** NOAA-20 と NOAA-21 の火点は、FIRMSですでに公開されています[2]。費用の記述はありません
- **火点の画素は375mで、建物1棟の被害は分かりません。** 後継の2機も同じ375mです[2]。細かさが上がるわけではありません
- **通過の時刻の間に起きた火は拾えません。** 極軌道の衛星は1日に数回しか同じ場所を通らない点は変わりません。静止衛星（ひまわりなど）の火点は10〜15分おきですが、画素は2km程度と粗いままです[2]
- **過去のデータの扱いは、使う側に残ります。** 過去の製品は残りますが[2]、新旧の衛星をまたぐ比較で差が出ないかを確かめる仕事は、受け取る側と事業者の間で決める必要があります

## 今、できること

1. FIRMSを初動の手順に組み込んでいる自治体・消防・損害保険は、11月2日までに、地図の既定の衛星、メール通知、自動取り込みの衛星の指定を NOAA-20 と NOAA-21 に変える[2]
2. 火点や夜間の光の解析を事業者から受け取っている場合は、「どの衛星のデータを使っているか」「Suomi NPP の配信終了後に何へ切り替えるか」「切り替えの前後で結果に差が出るか」を文書で確かめる
3. 衛星データの成果を受け取る仕様書に、「使った衛星の名前と観測の時刻」を書いてもらう項目を足す。長い期間の比較では、衛星が変わった年を報告書に記録してもらう

火点情報FIRMSの使い方と限界、夜間の光で漁船の分布を見る使い方は、ユースケース集で詳しく書いています。

→ ユースケース集：林野火災の延焼を、無料の衛星データ（NASA FIRMS）で追う https://spacify-jp.github.io/eisei-kouza/casebook/wildfire-hotspot-firms.html

→ ユースケース集：夜の衛星データで漁船の集まりを捉える、水産庁の取締り資料に見る使い方 https://spacify-jp.github.io/eisei-kouza/casebook/night-light-fishing-fleet.html

→ 本編：光学とSARの違い、解像度と観測頻度 https://spacify-jp.github.io/eisei-kouza/learn/common/common-optical-sar.html

## 出典

1. NOAA NESDIS「Update #2 - Cessation of Suomi National Polar-orbiting Partnership (S-NPP) data to users on November 02, 2026 1300 UTC and Decommissioning」（2026年10月19日） https://www.nesdis.noaa.gov/news/update-2-cessation-of-suomi-national-polar-orbiting-partnership-s-npp-data-users-november-02-2026-1300-utc-and-decommissioning-issued-october-19-2026-1400-utc
2. NASA Earthdata（FIRMS Team）「Transitioning from Suomi NPP VIIRS & OMPS: What FIRMS Users Need to Know」（2026年10月27日） https://www.earthdata.nasa.gov/news/blog/transitioning-from-suomi-npp-viirs-omps-what-firms-users-need-know
3. NASA Earthdata「Suomi NPP」（打ち上げ日と観測装置の一覧） https://www.earthdata.nasa.gov/data/platforms/space-based-platforms/suomi-npp
