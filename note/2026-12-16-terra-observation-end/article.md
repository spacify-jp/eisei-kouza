# 何年分もの衛星画像を比べるとき、何をそろえる？：NASAの衛星Terraが約27年の観測を終了、軌道のずれで変わった「撮影時刻」｜衛星データ入門

（note用の下書き・図解リッチ版。見出し画像は thumbnail.png）

「10年前の衛星画像と今の画像を並べて、変化を見てほしい」。会社でそう頼まれたとき、何をそろえれば正しく比べられるのかを、社内で聞ける人がいない。そんな人によい教材になる発表が、NASAから出ています。

（ここに ban-sdb-quiz.png｜https://satellite-to-decision.com/learn/?utm_source=note&utm_medium=article&utm_campaign=2026-12-16-terra-observation-end&utm_content=top#quiz）

NASAは2026年11月19日、地球観測衛星Terra（テラ）の科学データの取得を、12月1日で終えると知らせました[1]。打ち上げは1999年12月18日です[2]。6年の予定で設計された衛星が、約27年にわたって観測を続けました[1]。

結論を先に書きます。**長い期間の画像を比べるときは、「場所」と「季節」だけでなく、「撮影した時刻」と「どの衛星か」もそろえて見ます。** Terraの終わり方が、その理由を教えてくれます。

（ここに fig-1.png）

## 何が書かれているか

- **終わる理由は、機器の老朽化と軌道のずれです。** NASAは、衛星の機器が古くなり、軌道が少しずつずれていることを挙げています[1]
- **止まるのは新しいデータです。** これまでに集めたデータは、引き続き使えます[3]。更新されるデータが必要な人には、できるだけ早く別の製品へ移るよう求めています[3]
- **載っているセンサーは5つです。** 広い範囲を見るMODIS（モーディス）や、日本でもなじみのあるASTER（アスター）などです[1]

## 検定の範囲で読むと

サテライトデータビジネス検定の範囲でいえば、衛星の軌道と、センサーの選び方の具体例です。

Terraは、赤道の上をいつも午前10時30分ごろに通るように、燃料を使って軌道を直してきました[2][4]。毎回ほぼ同じ時刻に撮れば、太陽の高さがそろい、影の出方も似るからです。

ところが、残りの燃料を最後の操作に回すため、軌道を直す操作は2020年2月27日が最後になりました[4]。その後、通過の時刻は少しずつ早まりました。2020年の計画では、2022年に10時15分より早く、2025年12月に9時より早くなる見込みでした[4]。

朝早い時刻ほど太陽は低くなります。NASAは、影が長くなること、とくに山の多い場所で目立つことを挙げています[5]。**同じ山を同じ季節に撮っても、時刻が違えば影が変わります。** 影の違いを「地面の変化」と読み違えるおそれがある、ということです。

（ここに fig-time.png）

## 別の分野でも、衛星は入れ替わる

雨の観測でも同じことが起きています。JAXAは、衛星「しずく」のAMSR2に加えて、後継の「いぶきGW」に載せたAMSR3のデータも、欧州の機関に提供します[6]。**衛星には寿命があるので、似たセンサーを次の衛星に載せて、記録をつなぐ。** 陸の画像でも雨でも、この考え方は共通です。

つなぐときに気をつけるのが、細かさの違いです。火災の場所を示すNASAの「FIRMS」では、MODISの1画素は1km、後継にあたるVIIRS（ビアス）の1画素は約375mです[7]。

（ここに fig-2.png）

## 変わらないこと

- **「同じ場所の画像なら、そのまま比べられる」は、よくある誤解です。** 撮影の時刻、衛星、画素の大きさが違えば、地面が同じでも見え方は変わります
- **後継に替えても、火点の数はそのまま足せません。** 1画素の面積は、計算すると約7倍違います（1km四方と375m四方の比）。数え方の単位が変わるためです
- **ずれの影響は、小さいと見込まれています。** NASAは、科学への影響は最小限と予想し、影響の出方はセンサーごとに少しずつ違うとしています[4]。古いデータが使えなくなるわけではありません

## 今、できること

（ここに fig-actions.png）

1. **衛星の名前を確かめる。** 使っている資料や地図に「Terra」「MODIS」「ASTER」の文字がないかを見る。FIRMSの火点データなら、衛星の欄の「T」がTerraです[7]
2. **撮影の時刻を書き出す。** 比べる2枚の画像について、日付だけでなく時刻も並べる
3. **報告書に「どの年からどの衛星か」を残す。** 後で数字が跳ねたとき、地面の変化か、衛星の交代かを見分けられます

## もっと詳しく

（ここに link-quiz.png｜https://satellite-to-decision.com/learn/#quiz）

（ここに link-case1.png｜https://spacify-jp.github.io/eisei-kouza/casebook/wildfire-hotspot-firms.html）

## 説明してみよう

「なぜ衛星は、毎回ほぼ同じ時刻に同じ場所の上を通るように軌道を直すのか」を、「影」という言葉を使って1文で説明してみてください。

（ここに link-ai.png｜https://satellite-to-decision.com/ai/?utm_source=note&utm_medium=article&utm_campaign=2026-12-16-terra-observation-end&utm_content=ai）

社内に先輩がいなくても、衛星データは学べます。続きは無料の講座で。

## 出典

1. NASA「Terra」サイトの2026年のお知らせ（2026年11月19日掲載） https://terra.nasa.gov/2026
2. NASA「About Terra」 https://terra.nasa.gov/about
3. NASA Earthdata「Terra Transition Resources」 https://www.earthdata.nasa.gov/data/platforms/space-based-platforms/terra/terra-transition-resources
4. NASA「Terra Begins to Drift in Time」（2020年8月3日） https://terra.nasa.gov/news/terra-begins-to-drift-in-time
5. NASA「Terra Orbital Drift Information」 https://terra.nasa.gov/about/terras-orbit-changes/terra-orbital-drift-information
6. JAXA 第一宇宙技術部門「欧州気象衛星開発機構とJAXAが協定を更新」（2026年12月2日） https://www.satnavi.jaxa.jp/ja/news/2026/12/02/13340/index.html
7. NASA Earthdata「Active Fire Data Attributes for MODIS and VIIRS」 https://www.earthdata.nasa.gov/data/tools/firms/active-fire-data-attributes-modis-viirs
