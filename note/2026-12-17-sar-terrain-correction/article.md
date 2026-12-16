# SAR画像で山の斜面が明るいのは、地面が変わったから？：欧州のデータ基盤が「地形補正」つきの計算に対応｜衛星データ入門

（note用の下書き・図解リッチ版。見出し画像は thumbnail.png）

届いたSAR（電波で地表を撮る衛星）の画像で、山の片側の斜面だけが白く光っている。「ここで何か起きたの？」と聞かれて、答えに詰まる。社内に聞ける人もいない。そんな人によい教材になる発表が、欧州から12月11日に出ています。

（ここに ban-sdb-quiz.png｜https://satellite-to-decision.com/learn/?utm_source=note&utm_medium=article&utm_campaign=2026-12-17-sar-terrain-correction&utm_content=top#quiz）

2026年12月11日、欧州のコペルニクスのデータ基盤（Copernicus Data Space Ecosystem）が更新を発表しました[1]。対象は、衛星データをネット上で処理するしくみ「openEO」です。SARの明るさを計算する機能が作り直され、**地形補正（RTC：斜面の向きによる明るさの違いを、標高データを使ってならす処理）**つきで計算できるようになりました[1]。

結論を先に書きます。**山の斜面が明るいだけでは、地面が変わったとは言えません。まず「地形補正をした画像か」を確かめます。** ただし、補正をしても見えない斜面は残ります。

（ここに fig-1.png）

## 何が書かれているか

- **地形補正つきの明るさを計算できます。** 発表の原文では「gamma0 RTC」と書かれています[1]
- **計算が軽くなりました。** 作り直しで性能が大きく上がり、その場で計算する費用が下がるとしています[1]
- **利用者から要望が出ていた機能です。** 利用者の掲示板では2025年6月、担当者が「この基盤で使えるのは、斜面の明るさをならさない方式だけ」という趣旨で答えていました[2]。2026年1月には、開発が当初の期待より遅れていると説明しています[2]

## 検定の範囲で読むと

サテライトデータビジネス検定の範囲でいえば、センサの原理と、前処理（使う前にデータを整える作業）の具体例です。

SARは、真下ではなく斜めの方向に電波を当てます。衛星を向いた斜面では、広い範囲の反射がほぼ同時に戻ってきます。そのため画像では、斜面が細く縮み、明るい帯になります[3]。地面が変わっていなくても起きる、写り方のくせです。

（ここに fig-why.png）

地形補正は、標高データで斜面の形を調べ、実際に電波を返した面積に合わせて明るさを直します[3]。SARのデータを配る米国のアラスカ衛星施設（ASF）は、明るさを使うSARの多くの用途で、最初に必要な処理だと説明しています[3]。

## 別の分野でも、斜面の向きで見え方が変わる

土砂災害でも同じことが問題になります。大雨や地震のあと、SARの画像から崩れた斜面を探す使い方があります。衛星を向いた斜面は、急だと手前に倒れて重なって写ります（レイオーバー）。国の手引きでは、こうした見えない範囲で、崩れを見つける割合が著しく低いとされています[4]。

ふだんの山の画像でも、災害の判読でも、共通する原理は1つです。**SARの見え方は、地面の状態だけでなく「衛星から見た斜面の向き」でも決まります。**

## 変わらないこと

- **「補正すれば全部の斜面が見える」は、よくある誤解です。** 斜面が重なって写る所と、山の裏で電波が届かない影の所には、直すためのデータがありません[3]。ASFの製品では、この2つは「データなし」になります[3]
- **補正の質は、標高データの質で決まります。** ASFが使う標高データは、ほとんどの地域で30m間隔です。画像を10mの細かさで作っても、標高データは細かくなりません[3]
- **補正は、変化を見つける処理ではありません。** 斜面のくせをならすだけです。何が起きたかは、別の時期の画像や現地の情報と合わせて確かめます

（ここに fig-2.png）

## 今、できること

（ここに fig-actions.png）

1. **「地形補正（RTC）をしましたか」と聞く。** 山を含むSARの画像や報告書を受け取ったら、最初に確かめる
2. **重なりと影の場所を、地図で見せてもらう。** 「データなし」と示されるかは製品によるので、扱いも聞きます。見えていない斜面を「異常なし」と読み違えないためです
3. **前後の画像の条件をそろえる。** 衛星の進む向きが違うと、明るく見える斜面も変わります[4]。補正のない2枚を比べるときは、とくに注意します

## もっと詳しく

（ここに link-quiz.png｜https://satellite-to-decision.com/learn/#quiz）

（ここに link-case1.png｜https://spacify-jp.github.io/eisei-kouza/casebook/sar-landslide-screening.html）

## 説明してみよう

「なぜSARの画像では、山の片側だけが明るく写るのか」を、「斜め」という言葉を使って1文で説明してみてください。

（ここに link-ai.png｜https://satellite-to-decision.com/ai/?utm_source=note&utm_medium=article&utm_campaign=2026-12-17-sar-terrain-correction&utm_content=ai）

社内に先輩がいなくても、衛星データは学べます。続きは無料の講座で。

## 出典

1. Copernicus Data Space Ecosystem「What's new in openEO: Gamma0 RTC backscatter and accurate Sentinel-2 viewing angles」（2026年12月11日） https://dataspace.copernicus.eu/news/2026-12-11-whats-new-openeo-gamma0-rtc-backscatter-and-accurate-sentinel-2-viewing-angles
2. Copernicus Data Space Ecosystem 利用者の掲示板「Gamma0 terrain processing for Sentinel1」（2025年6月〜2026年1月の投稿） https://forum.dataspace.copernicus.eu/t/gamma0-terrain-processing-for-sentinel1/3817
3. Alaska Satellite Facility「Sentinel-1 RTC Product Guide」 https://hyp3-docs.asf.alaska.edu/guides/rtc_product_guide/
4. Satellite to Decision ユースケース集「災害直後の崩壊斜面を、衛星データのSAR判読で15災害から絞り込む」 https://spacify-jp.github.io/eisei-kouza/casebook/sar-landslide-screening.html （もとの出典は、国土技術政策総合研究所資料第1110号）
