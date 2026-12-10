# 湖のアオコを衛星データで毎週見張る：米国のCyANが2,000以上の湖を300m画素で監視し、ユタ湖では注意報を早めて約37万ドルの便益と試算された仕組みと、毒素は測れない限界：水道事業者や州の保健当局が、採水と遊泳の注意報を出す湖を絞る使い方。小さな湖と岸辺は測れない、冬と雲で欠ける、水面の近くしか見えない、という限界

（noteに貼る全文。全部を公開する。図は、サイトの記事の図を使う）

## この記事で分かること

- 米国の環境保護庁（EPA）、航空宇宙局（NASA）、海洋大気庁（NOAA）、地質調査所（USGS）の共同事業CyANは、2015年に始まり、欧州のSentinel-3衛星（画素300m）の画像から、全米の2,000以上の大きな湖と貯水池のアオコ（藍藻）の量を推定し、無償のウェブアプリで毎週見せている[1][2][3]
- 州の注意報と照らした検証では、87の湖で一致率73%、注意報の69%を衛星が捉えた[8]。ユタ湖の2017年の例では、現地の検査で見つからなかったアオコを衛星が先に捉え、注意報を早めたことで約37万ドルの健康被害を避けたと試算された[10]
- 測れるのは、幅が3画素（300m四方の画素3つ）以上ある湖の水面近くの藍藻の量だけで、毒素の量は測れない[4][8]。冬は約7割の湖でデータが欠ける[5]。衛星は「どの湖で採水するか」を決める材料で、注意報の根拠は採水の結果になる

（ここに ban-sdb-quiz.png｜https://spacify-jp.github.io/sdb-course/learn/?utm_source=note&utm_medium=article&utm_campaign=usecase-cyan-lake-bloom-monitoring&utm_content=top#quiz）

## どんな使い方か

アオコは、湖や貯水池で藍藻（シアノバクテリア）が増えて水面が緑色になる現象です。種類によっては毒素を出し、飲み水の取水や遊泳に注意が要ります。州の環境・保健当局や水道事業者は、採水して検査し、注意報を出すかどうかを決めます。

困りごとは、湖の数に対して採水の手が足りないことです。採水は場所ごとに人が出向いて行い、結果が出るまで日数がかかります。アオコは数日で広がったり、風で岸に寄ったりします。どの湖を、いつ採水するかを決める手がかりが要ります。

CyANは、衛星で湖ごとの藍藻の量を毎週推定し、「濃くなっている湖」を先に知らせる仕組みです。EPAは、州が採水の場所を絞り、注意報を出すかどうかを判断する材料に使っていると説明しています[7]。

（ここに図：split　衛星に任せることと、人が行うこと）

## 事例：米国のCyAN（本格運用、予報は試行）

**体制と期間**。CyANは2015年10月1日に正式に始まった、EPA、NASA、NOAA、USGSの共同事業です。2023年からは陸軍工兵隊も加わりました[1]。EPAは、もとの事業は2023年で一区切りとしつつ、Sentinel-3のデータは今後も公開し、毎年処理し直すと書いています[7]。

**データ**。使う衛星は、欧州の環境衛星Envisatの海色センサー（2002〜2012年）と、Sentinel-3A（2016年〜）、Sentinel-3B（2018年〜）の海色センサー（OLCI）で、画素の大きさは300mです[3]。画像から藍藻の量の指標を計算し、1日ごとの画像と、7日間の最大値をとった画像を配っています。指標は、1mLあたり約1万〜700万細胞の範囲に換算できます[3]。

**対象の湖**。EPAは対象を「最も大きな2,000以上の湖と貯水池」と書いています[2][7]。湖が300m四方の画素を少なくとも3つ収められることが条件です[4]。全米の約38万の水域のうち、この条件で測れるのは約2,300、全体の約0.6%と見積もられています[5]。

**使い方の例**。ウェブアプリ（CyANWeb）は無償で、湖ごとの藍藻の量の推移を毎週見られます[2]。EPAによると、ユタ州の水質部局は、衛星の画像が現地の採水の場所を絞るのに役立ち、関係機関に状況を伝える図としても使えると述べています[7]。携帯電話用のアプリは2024年12月末でEPAの対応が終わり、ウェブ版が続いています[2]。

**週ごとの予報（試行）**。EPAは2024年に、2,192の湖について、翌週（日曜〜土曜）にアオコが出る確率を出す実験的な予報を始めました。EPAは試験段階と位置づけ、アオコの発生を多めに予測しがちだが、見逃しは少ないと書いています[6]。

**効果の試算**。ユタ湖の2017年の例では、6月12日の現地の検査では見つからなかったアオコを、6月20日に衛星が捉えました。研究者は、衛星がなければ注意報が7日遅れ、約8,000人がさらされたと仮定し、避けられた胃腸の病気の費用を約37万ドル（幅は約5.5万〜106万ドル）と試算しています。著者自身が、この結果は全米の多くの湖を代表しないと断っています[10]。

## 2026年時点の限界

出典に書かれている限界と、衛星の性質からこの記事が導いたものを分けます。

（ここに図：limits　この使い方の5つの限界）

**技術的な限界（出典に書かれていること）**

- **測れる湖が少ない**。300m四方の画素を3つ以上収められる湖だけが対象で[4]、全米の水域の約0.6%です[5]。日本のため池や小さなダム湖の多くは、この大きさに届きません【要確認】
- **岸辺は測れない**。300mの画素では、アオコが寄りやすい岸に沿った場所を測れないことがあります[8]。遊泳場は岸にあるので、衛星の値が低くても岸で濃いことがあります
- **冬と雲で欠ける**。雲、太陽光の照り返し、雪と氷でデータが欠けます[4]。12月から3月中旬は、約7割の湖で有効なデータがありませんでした[5]
- **精度は条件つき**。11州・11年分の検証で、同じ日の現地データとの一致率は84%でした[9]。州の注意報との照合では、87の湖で一致率73%、注意報のうち衛星が捉えたのは69%（154件中107件）です[8]。3割前後は見逃すか、外します
- **研究段階の道具という位置づけ**。EPAは、アプリを実験的なもの、値を暫定のものとし、研究用の道具として扱うよう書いています[2]

**物理的に衛星では分からないこと**

- **毒素の量**。衛星は藍藻の量を推定するだけで、毒素は直接測れません[8]。毒素を出す種類かどうかも、採水して調べる必要があります
- **水の深い所**。衛星が見ているのは水面に近い層だけです[4]。水中に沈んでいる藍藻や、取水口の深さの状態は分かりません

## （仮）自社の業務に入れるなら

県の水道部局や水質の担当課が、湖とダム湖の水質の監視計画を見直す場面を、コンサルタントが支援する想定の例です。実在の手順ではありません。日本ではCyANのアプリは使えないため、同じ無償のSentinel-3や、欧州のSentinel-2の画像から自前で指標を計算する前提で書きます。

（ここに図：flow　衛星の指標を、水質の監視計画に入れる手順）

1. **測れる湖を選ぶ**。300m四方の画素が3つ以上入る湖を一覧にします[4]。入らない湖は、衛星の対象から外すか、分解能の細かいSentinel-2（画素20mの試行あり[11]）を検討します
2. **過去の画像と採水の結果を突き合わせる**。過去の採水の記録と衛星の値を並べ、どの値で採水したときに濃かったかを確かめます。米国の検証でも、一致率は7〜8割台でした[8][9]
3. **週ごとの指標で、採水の順番を決める**。7日間の最大値の画像[3]で濃くなっている湖から採水します。雲で欠けた週は、従来の定期の採水に戻します
4. **採水で毒素を確かめる**。衛星は毒素を測れないので[8]、注意報の根拠は検査の結果にします
5. **注意報と取水を判断する**。検査の結果で、遊泳の注意や取水口の切り替えを決めます。ユタ州の例のように、衛星の図は住民や関係機関への説明にも使えます[7]

必要な準備は、湖の一覧と面積、過去の採水の記録、画像を処理する担当者か委託先です。コンサルタントの仕事は、1と2の「衛星が使える湖と使えない湖」の線引きと、3の採水の順番の基準づくりです。

## 意思決定に使えるデータ

| 受け取るもの | 形式 | 決めること |
|---|---|---|
| 湖ごとの藍藻の量の指標（1日ごと、7日間の最大値）[3] | 画像（GeoTIFF）、アプリの地図[2][3] | 今週どの湖から採水するか |
| 湖ごとの指標の推移 | 時系列のグラフ[2] | 濃くなり始めた湖、採水の回数を増やす湖 |
| 翌週の発生確率（米国では試行）[6] | 湖ごとの確率 | 先回りの採水、住民への事前の周知 |
| データの欠け（雲、氷、照り返し）[3][4] | 画像の欠けの印 | 衛星に頼れない週、定期の採水に戻す判断 |
| 採水と毒素の検査結果 | 当局の記録 | 注意報、取水口の切り替え |

衛星は「どこを先に採水するか」を決める材料で、注意報と取水の判断は検査の結果で行います。

## 費用の考え方

- **データ**：Sentinel-3とSentinel-2の画像は無償です。CyANのウェブアプリも無償で公開されています[2]。米国内の湖なら、データとアプリに費用はかかりません
- **解析**：日本の湖に使う場合は、画像から指標を計算する処理が要ります。CyANと同じ指標を日本の湖で使うには、現地の採水との突き合わせで確かめる作業が要ります【要確認】
- **システム**：湖ごとの値を毎週集計し、担当者に知らせる仕組みです。既存の水質の監視の帳票やGISに取り込めるかが費用を左右します
- **運用**：採水と毒素の検査は、衛星を入れても残ります。衛星で減らせるのは「濃くない湖への空振りの採水」です
- **無償データで成り立つか**：大きな湖なら、無償データだけで成り立ちます。小さな湖は300mの画素では測れず[4]、Sentinel-2でも米国では試行の段階です[11]

CyANの事業費は公開されていません。効果の側では、ユタ湖の1件の試算として約37万ドルの便益があります[10]。これは費用の削減ではなく、避けられた病気の費用の推計で、条件の違う湖にそのまま当てはめられません。

仮定：県が5〜10の大きなダム湖を対象に、無償の画像から週1回指標を出す場合、費用の中心は、初年度の採水の記録との突き合わせと、毎週の処理と通知を回す担当者の人件費です。画像の購入は不要という前提です。

## 向いている条件、向いていない条件

（ここに図：scale　効きやすい条件から、効きにくい条件まで）

| 観点 | 向いている | 向いていない |
|---|---|---|
| 湖の大きさ | 300m画素が3つ以上入る大きな湖[4] | ため池、小さなダム湖、細長い湖 |
| 知りたいこと | 湖の沖で藍藻が増えているか[3] | 毒素の量[8]、岸辺の濃さ[8] |
| 季節 | 春から秋の発生期 | 冬、雪と氷のある時期[5] |
| 使い方 | 採水の場所と順番を絞る[7] | 採水をやめて衛星だけで注意報を出す |
| 体制 | 採水と検査の体制がある | 検査の手段がない |

## コンサルタントへの示唆

- **最初に、対象の湖の大きさを確かめる**。300m四方の画素が3つ入るかで、無償データで成り立つかが決まります[4]。日本では対象外の湖が多いと見込み、先に一覧で線を引きます
- **「衛星でアオコの毒を見張る」と言わない**。衛星は藍藻の量の推定で、毒素は測れません[8]。提案では「採水する湖と順番を決める材料」と書き、注意報の根拠は検査だと示します
- **効果は、採水の空振りの減り方で示す**。ユタ湖の約37万ドルは1件の試算で、多くの湖を代表しないと著者が書いています[10]。顧客の過去の採水の記録で、衛星の値と検査の結果がどれだけ合うかを先に確かめるのが筋です

## 関連する記事

- テーマから探す：[環境・水]（サイト内のページ）
- ユースケース集：[ノリ養殖の赤潮を衛星データで見張れるか](nori-red-tide-sgli-ariake.qmd)（日本の衛星で水の色の変化を見る例）
- ユースケース集：[沿岸のブルーカーボン調査の地点を、海洋の衛星データで絞る](coastal-tsm-blue-carbon.qmd)（水の濁りの分布から調査地点を絞る例）
- 講座：[衛星データの5つの強みと、それぞれの限界]（サイト内のページ）
- 講座：[データの入手方法と費用の考え方]（サイト内のページ）

## 出典

1. United States Environmental Protection Agency, "Cyanobacteria Assessment Network (CyAN)"（2024年11月25日更新、2025年1月19日時点の保存版） https://19january2025snapshot.epa.gov/water-research/cyanobacteria-assessment-network-cyan（現行のページ：https://www.epa.gov/water-research/cyanobacteria-assessment-network-cyan）
2. United States Environmental Protection Agency, "Cyanobacteria Assessment Network Application (CyAN app)"（2026年3月31日更新） https://www.epa.gov/node/219529、同 "CyAN App Fact Sheet"（2024年12月） https://19january2025snapshot.epa.gov/system/files/documents/2024-12/cyan-app-fact-sheet_december-2024_508compliant.pdf
3. NASA Ocean Biology Distributed Active Archive Center, "CyAN"（プロジェクトのページ） https://oceancolor.gsfc.nasa.gov/about/projects/cyan
4. United States Environmental Protection Agency, EnviroAtlas, "CyAN extent and bloom frequency"（データの説明書） https://enviroatlas.epa.gov/enviroatlas/DataFactSheets/pdf/Supplemental/CyANextentandbloomfrequency.pdf
5. Coffer, M. M. ほか, "Quantifying national and regional cyanobacterial occurrence in US lakes using satellite remote sensing", Ecological Indicators 111, 105976, 2020年 https://pmc.ncbi.nlm.nih.gov/articles/PMC8318153
6. United States Environmental Protection Agency, "Cyanobacterial Harmful Algal Blooms Forecasting Research"（2026年4月3日更新） https://epa.gov/water-research/cyanobacterial-harmful-algal-blooms-forecasting-research
7. United States Environmental Protection Agency, "EPA Research Partner Support Story: Satellite derived measures of cyanobacteria"（2025年4月1日、2026年5月29日更新） https://epa.gov/research-states/epa-research-partner-support-story-satellite-derived-measures-cyanobacteria
8. Whitman, P. ほか, "A validation of satellite derived cyanobacteria detections with state reported events and recreation advisories across U.S. lakes", Harmful Algae, 2022年, DOI: 10.1016/j.hal.2022.102191 https://pmc.ncbi.nlm.nih.gov/articles/PMC9677179
9. Mishra, S. ほか, "Evaluation of a satellite-based cyanobacteria bloom detection algorithm using field-measured microcystin data", Science of the Total Environment 774, 145462, 2021年 https://pubs.usgs.gov/publication/70222109
10. Stroming, S. ほか, "Quantifying the Human Health Benefits of Using Satellite Information to Detect Cyanobacterial Harmful Algal Blooms and Manage Recreational Advisories in U.S. Lakes", GeoHealth, 2020年, DOI: 10.1029/2020GH000254 https://pmc.ncbi.nlm.nih.gov/articles/PMC7446750
11. Schaeffer, B. ほか, "Cyanobacteria Assessment Network: Pilot study with Sentinel-2 derived chlorophyll data", ERDC/EL TR-26-12, 2026年 https://www.usgs.gov/publications/cyanobacteria-assessment-network-pilot-study-sentinel-2-derived-chlorophyll-data
