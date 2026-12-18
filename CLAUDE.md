# このリポジトリでの作業ルール（Claude向け）

Satellite to Decisionの教材を作るリポジトリ。章立てとパターンから原稿を生成する。

## サイトの構造

| フォルダ | シリーズ | 中身 |
|---|---|---|
| `landscape/` | 市場レポート | テーマごとのフォルダに、切り口ごとに1本 |
| `casebook/` | ユースケース集 | 1件につき1本 |
| `learn/` | 学習プログラム | 講座の章（`learn/<分野>/`）とケース問題（`learn/quiz/`） |
| `themes/` | テーマから探す | 自動で作られる。手で書かない |

- シリーズの名前は `_variables.yml` の `series`、テーマは `data/themes.yaml` にある
- 各シリーズの入口（`index.qmd`）、講座のページ（`learn/course-*.qmd`）、`themes/` は `python scripts/build.py nav` が作る。手で書かない、コミットしない
- 記事の「関連する記事」には、最初にテーマのページへのリンクを置く
- 「Sentinelで見られるユースケースと解析手法」（`learn/sentinel.qmd`）も `nav` が作る。もとは `data/sentinel_methods.yaml`（手法の説明と、`data/usecases.yaml` の番号）。手法やユースケースを足すときは、この yaml を直す。数字と仕様には出典の番号を付ける
- 英語版は固定ページだけ（`en/` の下）。`en/index.qmd`、`en/about.qmd`、`en/register.qmd` は手で書く。各シリーズの入口とSentinelの早見表の英語版は `nav` が作る（英語の文は `data/sentinel_methods_en.yaml` と `scripts/build.py` の `english_pages`）。日本語の固定ページを直したら、英語版も合わせて直す。記事は英語にしない
- メニューの英語化、言語の切り替え、有料登録のボタン、押下の記録は `design/track.html`。訪問者数の計測は `design/analytics.html`（Google Analytics 4、同意した人だけ）
- **無料と有料の線**：ユースケース集は全文無料。市場レポートは前半が無料、後半が有料。講座の章は最初の3分の1が無料。Sentinelの早見表は最初の節だけ無料。ケース問題と時事解説は全部無料。切り分けは `design/paywall.lua` が行い、有料の範囲は公開するサイトに出ない（各フォルダの `_metadata.yml` で指定）。記事は全文を書く。PDF、サイト内の検索、一覧の絞り込み、「テーマから探す」は有料版の機能なので、公開するサイトでは作らない
- **noteへの出し方**（シリーズごとに違う。`notefull` が自動で作り分ける）
  - ユースケース集：**全文を公開**（`note/usecase-<slug>/full.md`）
  - 市場レポート：**前半だけ**出し、「ここから先は有料です」とサイトへの誘導を付ける（`note/report-<テーマ>-<切り口>/full.md`）
  - 講座の章：**noteには出さない**（サイトだけ。note用のフォルダも作らない）
  - ユースケース集か市場レポートを書いたら、`python scripts/build.py notefull` を実行し、できた `full.md` も一緒にコミットする
- `news/`（時事解説）も `nav` が `note/<日付>-<話題>/article.md` から作る
- **図の在庫**（2026-12-09）：動画・講座・記事のために作った図は、`data/figure_library.json`（`python scripts/figure_library.py` が作る。main で図が変わると `figure-library` ワークフローが自動で作り直す）に目録として残る。**新しく図を作る前に、ここから探す**（`python scripts/figure_library.py <言葉>`）。note の購買段階の記事（`note-funnel/`）の図（`meta.yaml` の `figures` に説明）と、生成AIで作った文字なしの写真（`note-funnel/_photos/`、`photos.yaml`）も載る（2026-12-15 佐藤さんの依頼「図リストに保存して講座制作や動画制作に活用」）。生成AIの写真は「イメージ（生成AI）」と添えて挿絵・背景に使い、数字・地図・衛星画像の代わりにはしない。X の下書きでは `image: eisei-kouza:<ref>` と書くと、その図を投稿のときに PNG にして付ける（spacify-jp/sdb-course-private の `ops/x/post.py`）。note でも、同じ中身の図があれば作り直さずに使う
- **動画は図解を中心にする**（2026-12-09）：すべての動画で、台本を書く前に何を図解するかを決める（`patterns/outputs/video.md` の「図解の設計」。`figure_plan:` と、種類ごとの最低枚数。`verify_script.py` が点検する）
- **動画の図は絵で描く**（2026-12-10 佐藤さんの決定。日本語・英語のすべての動画）：箱と矢印だけの図（flow・split・cards など）は動画に使わない。図は `type: illust`（人・衛星・建物・乗り物などの部品で描く絵のコマ。`scripts/illust.py`、書き方は `patterns/figures.md` の「illust の書き方」）。台本を書く前に**絵を描く工程**を挟む：`figures/<id>.yaml` を illust で書く → `python scripts/figures.py <id>` → SVG を1枚ずつ見て直す → `python scripts/verify_script.py --art video/<id>/script.yaml` を通す。`video` ワークフローも動画を作る直前に同じ点検をし、通らない動画は作らない。サムネイルはその絵から毎回違う形で自動で描く（`scripts/thumb_figs.py`）。試しに作るだけなら Actions の video を `privacy: none` で動かす（投稿せず、動画とサムネイルが成果物 videos に入る）

## 発信の読者（2026-12-08 決定）

**メインのターゲットは3つの場面**（佐藤さんの決定。絶対）。すべての発信（note・YouTube 日英・X・LINE・Udemy・メール）、SEO の言葉、決め台詞・コピーをこの3つに寄せる。決め台詞・場面ごとの SEO の言葉・プロフィール文は `patterns/persona.md` の先頭。台本・記事には `scene:`（1〜4）を書く。

| 場面 | 課題 | 役割 |
|---|---|---|
| 1 新しい分野 | 社内に教えられる先輩がいない | 先輩の代わり |
| 2 転職 | 社内育成の外に出て、自分で学ぶしかない | 自習の道筋 |
| 3 評価の物差しがない | できる人を見分けられない | 認定という物差し（サテライトデータビジネス検定は外部の検定。独自資格は当社で、検定とは別のもの） |
| 4 担当業界の事例が少ない | 担当業界の最新の活用事例が見つからない | 市場を読む（sdb-course の `articles/` と業界のページ） |

「非公式」「運営団体とは関係ありません」の注意書きは、動画・記事・説明欄に書かない（2026-12-10 佐藤さんの決定。sdb-course と同じ）。そのかわり、公式・公認・監修と読める書き方もしない。独自資格の名前は「衛星データビジネス活用」（2026-12-10 に「衛星データマーケッター」から改名。中の名前 `marketer` は変えない）。

**YouTube（日本語）の行き先**（2026-12-11）：説明欄の先頭のリンク（`scripts/video.py` の `TOP_LINKS`）と最後の案内（`END_CARDS`）は、台本の `scene` で決まる。場面4は `industry:`（sdb-course の `data/industries.json` の id。agri、fish、public など）で業界のページ `articles/industry/<id>/` へ。解析の実務者向け（AIで解析のシリーズ、`lecture-codex-*`）は `route: analysis` で解析エンジニア講座 `courses/analysis/` へ。場面1以外の動画は、行き先の前に10問力試しの行（`QUIZ_LINK`、`utm_content=quiz`）も置く（2026-12-13 佐藤さんの決定。投稿済みの分は `scripts/desc_quiz_line.py` で足す。1回に25本まで）。投稿済みの動画の説明欄は `scripts/desc_refresh.py` で直す（投稿済みの台本には scene などを書き足さない。台本の点検が古い台本の中身で止まるため、行き先の対応表は desc_refresh.py の中に持つ）


note・YouTube（日本語）・X の題材選びと言葉づかい、毎週の改善（`video_playbook.md`・`note_playbook.md`）は、次の2人に向ける。定義・課題マップ（32件、根拠の区分 A/B/C）・優先5課題・教材と発信の8原則・検索される言葉は `patterns/persona.md`（正本）。台本・記事には、解く課題を `issue:` で書く。区分C の課題は断定しない。

1. **サテライトデータビジネス検定を受けようとしている社会人**（主軸）
2. **宇宙産業への転職を考えている人**（「検定は業界の基礎を学んだことを示す材料の1つ」として取り込む）

自治体・法人・海外向け、独自資格の売り込みは、当面、発信の題材と見出しに使わない（ページと仕組みは残す）。講座の章とユースケース集・市場レポートの中身の読者（`audiences.yaml` の各読者）はそのまま。

## 「未作成の章を作って」と頼まれたら

1. `python scripts/build.py check` で章立てに誤りがないか確かめる。誤りがあれば直さずに報告する
2. `python scripts/build.py todo` で対象の章を確認する。一度に作るのは3章まで
3. 章ごとに次を読む
   - `syllabus/` の該当部品（goals、must_include、material、strengths、tradeoffs）
   - `patterns/chapter_types/<type>.md`（見出しの並び）
   - `patterns/audiences.yaml` と `patterns/depths.yaml` の該当項目
   - `patterns/strengths.yaml`、`patterns/tradeoffs.yaml` の該当項目
   - `patterns/style.md`（必ず守る）
   - `data/sources.yaml`（タグが合う資料）
4. 資料を実際に読んで裏を取る。足りなければ公的資料を探し、`data/sources.yaml` に追記する
5. 原稿を `learn/<章立てのファイル名>/<id>.qmd` に書く。手本は `learn/survey/survey-road-slope-screening.qmd`
6. 図を `figures/<id>.yaml` に書き、`python scripts/figures.py <id>` で作る。型と入れる位置は `patterns/figures.md` に従う。できた図を1枚ずつ見て、文字のはみ出しや重なりがないか確かめる
7. `outputs` に指定された出力を、`patterns/outputs/` の型に従って作る
8. 章立ての `status` を `done` にする
9. `python scripts/build.py check` と `nav` を実行し、通ることを確かめる
9-2. 「公開前の点検」の手順を行う（`python scripts/verify.py`）。**講座の章は note に出さないので、note用のフォルダ（`note/<id>/`）は作らない。`notefull` も実行しない**
10. ブランチ（毎朝の自動実行では `learn/<日付>`）を作ってプルリクエストを出す。説明欄に、章ごとの確かめきれずに外した記述、点検の「印」の一覧を書く

### 毎朝の自動実行で作る章の順番

1回に2章まで。**資格の教材を先に揃える**（衛星データマーケッター2級 → その他）。次の順で、`status: todo` のものを上から選ぶ。`codex-*`（解析教材）は別のタスク「解析教材の章の作成」が作るので、このタスクでは飛ばす。`status: hold` の章は作らない（順番待ち）。全部終わったら、`python scripts/build.py todo` の順に進む。

1. `marketer-read-results`（解析結果の読み方）
2. `marketer-accuracy-field-check`（精度の条件と、現地確認の役割）
3. `marketer-policy-procurement`（制度と国の調達の方針）
4. `marketer-workflow-fit`（業務の流れのどこに入れ、何を決める材料にするか）
5. `marketer-market-proposal`（市場の動きと提案の筋）
6. 残りの `survey-*`、`agri-*`、`common-*` の todo
7. マーケッター2級が揃ったら（`python scripts/build.py cert` で 2級 が全部 ○）、`syllabus/marketer.yaml` の1級（`hold`）を `todo` に変えてから続ける

### 「解析教材の章を作って」と頼まれたら（毎朝の自動実行「解析教材の章の作成」も同じ）

衛星データ解析エンジニアの教材（`syllabus/codex.yaml`、章の型 `codex`）。上の「未作成の章を作って」と同じ手順で、次の点だけ違う。

- 対象は `codex-*` の `status: todo` だけ。`courses/codex.yaml` の並び順（第0部から）に作る。1回に2章まで
- **テキストベース**：コードは「AIへの指示文」と「誤りを仕込んだ抜粋（10行以内、擬似コードでよい）」で示す。実行環境を前提にしない。動くことを保証する文を書かない
- 衛星の仕様（波長帯の番号、処理の段階の名前）は公式資料で確かめて出典を付ける。確かめられなければ書かない（本文に印を付けない）
- 図は `figures/<id>.yaml` に1〜2枚（しくみの図、おかしな結果の例）
- ケース問題（`learn/quiz/<id>.qmd`）は、誤りを仕込んだコードか結果から問題を見つける形で、四肢択一1問＋短答1問
- 2級（第0〜3部）が揃ったら（`python scripts/build.py cert`）、`syllabus/codex.yaml` の1級（`hold`）を `todo` に変えてから続ける
- ブランチは `learn/<日付>-codex`

## 「今日のnote記事を作って」と頼まれたら（毎朝の自動実行も同じ）

1. `data/news_sources.yaml` の情報源を調べ、`patterns/outputs/news.md` の基準を満たす話題を選ぶ。最大3本。基準を満たす話題が足りなければ、本数を減らす。1つもなければ作らず、その旨を報告して終わる
2. 話題ごとに、発表元の資料を読んで `note/<日付>-<話題>/article.md` を書く
3. 同じフォルダに `figures.html` を書き、`python scripts/note_figs.py <フォルダ名>` で見出し画像・図・リンクの画像（PNG）を作る。作り方と決まり（見出し画像は場所・数字・対象の絵で具体的に、リンクは「ここをタップ！」の画像に）は `patterns/outputs/note_figures.md`、手本は `design/note/example.html`。先に `apt-get install -y fonts-noto-cjk` を入れる。できた画像を1枚ずつ見て、文字のはみ出しや切れ、数字の誤りがないか確かめる
3-2. `patterns/outputs/note_learnings.md`（note の数字から分かったこと）を読み、題名と見出し画像に反映する
3-3. `python scripts/note_course_link.py <フォルダ名>` で、冒頭（最初の段落の後）に講座のサイトへのバナーを入れる（場面は `sns.md` の1行目の `scene:`。場面1は10問力試し、場面2は宇宙業界の仕事入門、場面3は試験情報と勉強法）。投稿のとき、Mac の投稿の仕組みがこのバナーを「この記事を書いている人」（紹介文＋サイトのトップへの画像 `design/note/banners/ban-author.png`）に入れ替える（2026-12-10）。記事に紹介文を自分で書かない
4. 「公開前の点検」の手順を行う（`python scripts/verify.py`、`sns.md` の作成）。結果の「印」の一覧をプルリクエストの説明欄に貼る
4-2. `python scripts/build.py nav` を実行し、サイトの時事解説のページ（`news/`、自動で作られる）ができることを確かめる。`article.md` の形は `patterns/outputs/news.md` の「サイトへの掲載」に従う
5. ブランチ `note/<日付>` を作り、プルリクエストを出す。説明欄に、記事ごとの題名、出典、確かめきれずに外した記述を書く
6. 最後に、作った本数と題名、プルリクエストの場所を短く報告する

**note は表を使わず図に、URL つきのバナーを多く**（2026-12-15 佐藤さんの指摘「Noteの記事この表はひどいよ。がぞうにして」「NoteはURL付与されたバナーを多用するようにして。仕組みにくわえて」）：note は表（| … |）に対応していないので、note に出す記事（時事解説・ユースケース・市場レポートの note 用、`note-funnel/`）には表を書かず、`scripts/note_panels.py` の `table`・`steps` で図にする。文字だけの長い一覧も図にする。バナー（「（ここに ban-xxx.png｜URL）」）は節ごとに置き、「質問はありますか？」と「AIに聞く」（ban-ai、`/ai/`）を入れる。決まりの本体は `patterns/outputs/note_funnel.md` の「表・一覧・バナー」

**講座のサイトへのリンクを積極的に貼る**（2026-12-10、佐藤さんの依頼）：note は冒頭に「この記事を書いている人」（紹介文と、押すと講座のサイトのトップへ飛ぶ画像。文面は佐藤さんの確定版で、Mac の `run_queue.py` の `AUTHOR_TEXT`。投稿のときに自動で入り、投稿済みの記事にも毎朝少しずつ差し込む。画像の作り直しは `design/note/author.html`）。冒頭の講座のバナー1枚（`scripts/note_course_link.py`。ユースケース集・市場レポートの full.md は `notefull` が自動で入れる）と、最後のバナーの先頭2枚（`build.py` の `NOTE_BANNERS`。10問力試しと宇宙業界の仕事入門）。YouTube は説明欄の題名のすぐ下に、場面に合う講座のページ（`video.py` の `TOP_LINKS`。投稿済みの分は `scripts/desc_top_link.py` で直した）。行き先は spacify-jp/sdb-course のページだけにし、utm を付ける。X は非公開のリポジトリの `ops/x/post.py`（`auto_link`）

noteへの投稿は、利用者の Mac の定期タスク「noteへの自動投稿」が行う（`note/<フォルダ>/article.md` と画像を使う。「（ここに 名前.png｜URL）」は押すと飛ぶ画像になり、figures.html のある記事には最後のバナーが付く。スクリプトは利用者の Mac の `Documents/note_autopost`）。Claudeはこの手順の中では投稿しない。プルリクエストが main に入ると、同じ記事がサイトの「時事解説」に公開される。

## 「note の購買段階の記事を書いて」と頼まれたら（毎日の自動実行「note の購買段階の記事」も同じ。2026-12-14）

note に、購買段階（認知 → 興味 → 信頼 → 検討 → 購入 → 継続）の13種類の記事を、毎日2〜3本出す（佐藤さんの依頼）。決まりは `patterns/outputs/note_funnel.md`、設定と公開順は `data/note/funnel.yaml`、点検は `scripts/note_funnel.py`。記事は `note-funnel/<番号>-<英字>/`（`note/` の時事解説とは別。サイトには出ない）。Mac の自動投稿（queue.yaml の funnel）が番号の順に1日3回、1本ずつ公開する。

1. `python scripts/note_funnel.py status` と `next` で、段階と今日書く記事を確かめる（待ちが6本以上なら書かない）。plan が足りなければ、段階の mix と slots に合わせて案を足す
2. `patterns/outputs/note_learnings.md`・`persona.md` を読み、`src` の根拠（無料の章・用語集・仕事入門・試験情報・`casebook/` など、公開しているものだけ）を読んで書く。会員の章・模擬試験は使わない
3. どの記事にも、`## 次に読む記事`（公開済みの note の URL）と、サイトの無料の入口への URL つきバナー（utm つき）を**節ごとに4枚以上**、「## 質問はありますか？」と「AIに聞く」のバナー（ban-ai）を入れる。表は書かず、表と長い一覧は `panels.yaml` の `table`・`steps` で図にする（`note_funnel.md` の「表・一覧・バナー」）。`meta.yaml` を書く
3-2. 形式は `next` の `format`（text か lp。A/B で比べる）。lp は `panels.yaml` を書いて `python scripts/note_panels.py note-funnel/<フォルダ>` で図を作る（`note_funnel.md` の「形式の比べ」）
4. `python scripts/note_funnel.py check note-funnel/<フォルダ>` と `python scripts/verify.py note-funnel/<フォルダ>/article.md` を通す
5. 別の目の点検（サブエージェント）：事実が根拠と合うか、型の構成になっているか、次に読む記事とサイトの入口が話の続きになっているか、約束・公式と読める書き方・非公式・マーケッターが無いか
6. ブランチ `note/<日付>-funnel` でプルリクエスト（自動マージの対象）
7. 2026-12-18 から型14「体験と気づき」（`data/note/stories.md` の佐藤さんのネタだけで書く）と読み物の型2を混ぜ、題名は45字まで・数字入り、タグに広く読まれているタグを1つ入れる（`note_funnel.md` の「note の中で見つけてもらう」）。マガジンは `data/note/magazines.yaml`

## 「今日の市場レポートを作って」と頼まれたら（毎朝の自動実行も同じ）

1. `python scripts/build.py check` を通す。次に `python scripts/build.py reports 2` で、次に書く2本（テーマと切り口）を確かめる
2. `landscape/topics.yaml` に `id` のないテーマがあれば、英小文字の短い `id` を付ける（例：農業 → `agri`）。それ以外の行は書き換えない
3. 書くテーマが残っていなければ、作らずに「テーマが残っていません。`landscape/topics.yaml` に足してください」と報告して終わる
4. 1本ごとに `patterns/outputs/report.md` の手順どおりに書く。下調べは `data/market-report-2026-10/` の該当する章。**数字と事例は、必ず出典の原文を開いて確かめる**
5. 図を `figures/report-<テーマのid>-<切り口>.yaml` に書き、`python scripts/figures.py report-<テーマのid>-<切り口>` で作る。1枚ずつ見て確かめる
6. note用の要約を `note/report-<テーマのid>-<切り口>/` に作る（`article.md` と `figures.yaml`。`python scripts/figures.py report-<テーマのid>-<切り口>` で、見出し画像と図のPNGもできる）。note の見出し画像は `figures.html` の `thumbnail` で作り直す（`patterns/outputs/note_figures.md`。`python scripts/note_figs.py report-<テーマのid>-<切り口>`）
7. `python scripts/build.py check` と `nav` を通す
8. ブランチ `landscape/<日付>` を作り、プルリクエストを出す。説明欄に、記事ごとの題名、主な出典、確かめきれずに外した記述を書く
9. 最後に、作った本数と題名、残りの本数、プルリクエストの場所を短く報告する

市場レポートの読者はコンサルタント。価格表、有料の報告書の中身、非公開の契約金額は書かない。

## 「今日のユースケースの記事を作って」と頼まれたら（毎朝の自動実行も同じ）

1. `python scripts/build.py check` を通す。次に `python scripts/build.py usecases 3` で、次に書く3本を確かめる
2. 書くものが残っていなければ、作らずに「ユースケースが残っていません。`data/usecases.yaml` に足してください」と報告して終わる
3. 1本ごとに `patterns/outputs/usecase_article.md` の手順どおりに書く。`data/usecases.yaml` の行は下調べ。**出典を開いて確かめる。限界と費用は、出典にあることを優先する**
4. 記事を書いたら、`data/usecases.yaml` の該当する行に `slug:` を足す。ほかの行は書き換えない
4-2. 「公開前の点検」の手順を行う（`python scripts/verify.py`、note用フォルダの `sns.md` の作成）。結果の「印」の一覧をプルリクエストの説明欄に貼る
5. 図を `figures/usecase-<slug>.yaml` に書き、`python scripts/figures.py usecase-<slug>` で作る。1枚ずつ見て確かめる
6. note用の要約を `note/usecase-<slug>/` に作る（`article.md` と `figures.yaml`）。同じコマンドで、見出し画像と図のPNGもできる。note の見出し画像は `figures.html` の `thumbnail` で作り直す（`patterns/outputs/note_figures.md`。`python scripts/note_figs.py usecase-<slug>`）
7. `python scripts/build.py check` と `nav` を通す
8. ブランチ `casebook/<日付>` を作り、プルリクエストを出す。説明欄に、記事ごとの題名、主な出典、確かめきれずに外した記述を書く
9. 最後に、作った本数と題名、残りの本数、プルリクエストの場所を短く報告する

## 「今日の英語の事例動画を作って」と頼まれたら（毎朝の自動実行も同じ）

1. `python scripts/build.py envideos` で、作る候補（公開済み・海外/両方・英語動画が未作成）を確かめる。1回に1本。無ければ作らず報告して終わる
2. 先頭の候補を1つ選ぶ。もとの日本語記事（`casebook/<slug>.qmd`）と `data/usecases.yaml` の行を読む。`source_url` を開いて、事例・数字・費用を確かめる
3. `video/usecase-<slug>-en/script.yaml` を、`patterns/outputs/video.md` の「英語の事例動画」と手本に従って書く（英語、US発音の声。図は英語で2枚以上、`patterns/outputs/video.md` の「図解の設計」）
4. `python scripts/video.py usecase-<slug>-en --slides` でスライドだけ作り、文字のはみ出しや折り返しを1枚ずつ見て直す（動画の生成と投稿は GitHub 側で行うので、ここでは作らない）
5. ブランチ `video-en/<日付>` を作って台本をコミットし、プッシュしてプルリクエストを出す。説明欄に、題名・もとの事例・主な出典・確かめきれずに外した記述を書く
6. 英語チャンネルへの投稿は自動。台本が main に入ると、`video` ワークフロー（毎時の見回り）が未投稿の台本を見つけて動画を生成し、英語チャンネルに**公開（public）**で投稿する。こちらから投稿操作はしない
7. 作った本数と題名、プルリクエストのURLを短く報告する

## 「今日の英語の市場レポート動画を作って」と頼まれたら（毎朝の自動実行も同じ）

1. `python scripts/build.py enreports` で、作る候補（海外向けの切り口で英語動画が未作成）を確かめる。1回に1本。無ければ作らず報告して終わる
2. 先頭の候補を1つ選ぶ。その切り口の `sources`（`patterns/report_angles.yaml`）が指す `data/market-report-2026-10/` の章を下調べとして読む
3. **出典の原文を開いて、数字・年・出どころを確かめる**。下調べメモの数字をそのまま写さない。確かめられない数字は台本から外す（字幕には出さない）。足りなければ公的資料や発表元を探す
4. `video/report-<テーマid>-<切り口>-en/script.yaml` を、`patterns/outputs/video.md` の「英語の市場レポート動画」と手本に従って書く（英語、US発音の声、`series: MARKET`。図は英語で2枚以上、「図解の設計」）
5. `python scripts/video.py report-<テーマid>-<切り口>-en --slides` でスライドだけ作り、文字のはみ出しや折り返しを1枚ずつ見て直す
6. ブランチ `video-en/<日付>` を作って台本をコミットし、プッシュしてプルリクエストを出す。説明欄に、題名・切り口・確かめた主な出典（原文のURL）・確かめられず外した数字を書く
7. 英語チャンネルへの投稿は自動。台本が main に入ると、`video` ワークフロー（毎時の見回り）が未投稿の台本を見つけて動画を生成し、英語チャンネルに**公開（public）**で投稿する。こちらから投稿操作はしない
8. 作った本数と題名、プルリクエストのURLを短く報告する

## 「今日の日本語の講義動画を作って」と頼まれたら（毎朝の自動実行も同じ）

1. `python scripts/build.py javideos` の「講義動画」で、作る候補（公開済みの章で、動画が未作成）を確かめる。1回に1本。無ければ作らず報告して終わる
2. 先頭の候補を1つ選ぶ。章の原稿（`learn/<シリーズ>/<章のid>.qmd`）、同じ章のケース問題（`learn/quiz/<章のid>.qmd`）、章の図（`figures/<章のid>.yaml`）を読む。`{{< var >}}` の値は `_variables.yml` で確かめる
3. `video/lecture-<章のid>/script.yaml` を、`patterns/outputs/video.md` の「日本語の講義動画」「題名（SEO）と、資格の案内」と手本に従って書く（声は台本に書かない（`video/voices.yaml` から動画ごとに自動で選ばれる）、「一緒にやってみよう」と「宿題」を必ず入れる。図は3枚以上（「図解の設計」）。題名はキーワードを先頭近くに・40字以内。資格の案内は自動で最後に入る。**長さは1本5分前後**（2026-12-18 佐藤さんの決定。ナレーション2,600字まで。長い章は `lecture-<章のid>-1`・`-2` の2本に分け、題名に「その1」「その2」）
4. `python scripts/video.py lecture-<章のid> --slides` でスライドだけ作り、文字のはみ出しや折り返しを1枚ずつ見て直す（動画の生成と投稿は GitHub 側で自動）
4-2. **別の目で点検する**：`python scripts/verify_script.py video/lecture-<章のid>/script.yaml` を通したあと、サブエージェント（台本を書いていない Claude）に、台本・章・ケース問題と `patterns/outputs/video_review.md` を渡して点検させ、A（事実・数値）は全部、B（分かりやすさ）は可能な限り直す。直したら `verify_script.py` をもう一度通す。点検の件数（A・B）をプルリクエストの説明欄に書く
5. ブランチ `learn/<日付>-video` を作って台本をコミットし、プッシュしてプルリクエストを出す（講座の章から作るので `learn/` の下。自動マージの対象）。説明欄に、題名・もとの章・宿題に使ったケース問題を書く。マージ（自動）後、日本語チャンネルに public で投稿される
6. 作った本数と題名、プルリクエストのURLを短く報告する

## 「今日の日本語の事例動画を作って」と頼まれたら（毎朝の自動実行も同じ）

1. `python scripts/build.py javideos` の「事例動画」で、作る候補（公開済みの記事で、動画が未作成）を確かめる。1回に1本。無ければ作らず報告して終わる
2. 先頭の候補を1つ選ぶ。記事（`casebook/<slug>.qmd`）と `data/usecases.yaml` の行、図（`figures/<slug>.yaml`）を読む。`source_url` を開いて、事例・数字・費用を確かめる
3. `video/usecase-<slug>/script.yaml` を、`patterns/outputs/video.md` の「日本語の事例動画」「題名（SEO）と、資格の案内」と手本に従って書く（声は台本に書かない（`video/voices.yaml` から動画ごとに自動で選ばれる）。図は3枚以上（「図解の設計」）。題名はキーワードを先頭近くに・40字以内。資格の案内は自動で最後に入る）
4. `python scripts/video.py usecase-<slug> --slides` でスライドだけ作り、文字のはみ出しや折り返しを1枚ずつ見て直す
4-2. **別の目で点検する**：講義動画の 4-2 と同じ（`verify_script.py` → サブエージェントの点検（記事と出典を渡す）→ 直す → もう一度 `verify_script.py`）
5. ブランチ `casebook/<日付>-video` を作って台本をコミットし、プッシュしてプルリクエストを出す（事例記事から作るので `casebook/` の下。自動マージの対象）。説明欄に、題名・もとの事例・主な出典を書く。マージ（自動）後、日本語チャンネルに public で投稿される
6. 作った本数と題名、プルリクエストのURLを短く報告する

## 「今日の検定対策の動画を作って」と頼まれたら（毎日の自動実行も同じ）

サテライトデータビジネス検定 対策講座（サイトは spacify-jp/sdb-course）の、無料の範囲（第1〜2章）を1ステップ1本の動画にする。原稿の正本は sdb-course の `course/chapters/ch01.js`・`ch02.js`（会員の章 第3章以降は**動画にしない**。原稿を公開の場所に出さないため）。

1. `video/exam-ch*/` を見て、まだ台本の無い最初のステップを選ぶ（ch01 の s1 → s8 → tf、次に ch02 の s1 → s8 → tf）。1回に1本。全部あれば作らず報告して終わる
2. `patterns/outputs/video_learnings.md`（数字から分かったこと）を読む。章のファイルから、そのステップの lead・body・checks（4択）・sources を読む。**台本の事実は章にあるものだけ**（年・数字・順番・解釈を足さない）
3. `video/exam-<章>-<ステップ>/script.yaml` を、`video/exam-ch01-s1/script.yaml` を手本に書く。決まり：
   - `series: EXAM`、`kicker: サテライトデータビジネス検定 対策講座`、`number`（通し番号）、`total: 106`、`intro: false`、`promo: false`、`cert: false`
   - `playlist: サテライトデータビジネス検定 対策講座（第1〜2章・無料）`
   - `release:` は、今ある exam の台本のいちばん遅い release の翌日（毎日1本ずつ出る。その日の朝の見回りで作って投稿）
   - `links:` に無料の講座のトップ（`https://satellite-to-decision.com/`。そのステップへのリンクは cta に書く）と Kindle 版（`https://satellite-to-decision.com/book/`）。題名は「〜｜サテライトデータビジネス検定 第N章①」の形（`yt_title`）
   - **図解（絵を描く工程）**：`patterns/outputs/video.md` の「図解の設計」に従う。台本の先頭に `figure_plan:`、本文の要点は図を2〜3枚。図は**絵で描く**（`type: illust`。年表は3コマ、対比は2コマ、4つの区別は2×2、数字は大きな数字＋絵。箱と矢印の flow・cards・split は使わない）。`figures/exam-<章>-<ステップ>.yaml` に書き、`python scripts/figures.py exam-<章>-<ステップ>` で作って1枚ずつ見て直し、`python scripts/verify_script.py --art video/exam-<章>-<ステップ>/script.yaml` を通す。手本：`figures/exam-ch01-s4.yaml`・`exam-ch01-s6.yaml`
   - 場面：表紙（問いと答え）→ この動画で押さえること → 本文の要点2〜4場面（図を中心に。表・箇条書きは図にしにくいものだけ）→ 練習問題（checks から1問、ア〜エ、正解の位置は前の動画と変える）→ 正解と理由 → 宿題（別の1問。答えは言わず無料の講座へ）→ cta（無料の講座のそのステップ）
   - credits は出典名（章の sources のとおり）。「非公式」「主催者とは関係ありません」の注意書きは入れない（2026-12-10 佐藤さんの決定）
   - `say` は字幕にそのまま出る。略語・型番は元の表記（NASA、JAXA、GPS、H-IIA）で書き、読み仮名（ナサ、ジーピーエス）にしない。読みは `video/readings.yaml` に足す（2026-12-16 佐藤さんの指摘。`verify_script.py` が止める）
   - `scene: 1`（場面1）を書く
   - 合格の保証、「公式」と紛らわしい言い方、試験の出題の傾向の断定はしない
   - サムネイル：`thumb_a`・`thumb_b`・`thumb_note` と、読み手の困りごとを会話にした `thumb_chat`（台本にある事実だけ。`patterns/outputs/video.md` の4）。型と赤丸・ハンコは自動で変わる
   - `issue: 2`（練習問題）を基本に、`patterns/persona.md` の8原則に合わせる：宿題は「自分の言葉で説明してください」の問いにしてよい、新しい用語は3つまで・初出で言い換え、そのステップに「よくある誤解」か限界があれば1場面にする、5分前後
4. `python scripts/video.py exam-<章>-<ステップ> --slides` で文字のはみ出しを見る。`python scripts/verify_script.py` を通す
5. 別の目の点検：サブエージェントに台本と章のそのステップの本文・確認問題・出典だけを渡し、`patterns/outputs/video_review.md` で点検させる。A（事実）は全部直す
6. ブランチ `learn/<日付>-exam` でプルリクエスト（自動マージの対象）。マージ後、release の日の見回りで日本語チャンネルに public で投稿される

## ショート動画（2026-12-18 佐藤さんの決定）

検定対策の本編（`exam-*`）を投稿したら、`.github/workflows/shorts.yml` が毎日1本（18:37）、縦のショート（約1分）を作って日本語チャンネルに投稿する。中身は本編の練習問題 → 正解と理由の頭 → 「解説の続きは本編の動画で」。作るのは `scripts/short.py`（本編と同じ声。`--slides` で縦の画面だけ）、投稿は `scripts/youtube_upload.py <id> --short`、記録は `video/<id>/short.json`。説明欄に本編・講座のステップ・10問力試しのリンク（`utm_content=short`）。台本の `short: {q_say, a_say, end_say}` で文を変えられ、`short: false` で作らない。毎日の分を止めるときは `video/PAUSE` に `SHORTS` の行を書く。試すときは Actions の shorts を `privacy: none` で動かす

## 「今日の転職向けの動画を作って」と頼まれたら（週2回の自動実行も同じ。2026-12-10）

場面2（会社の研修がないので、ひとりで学ぶしかない）と②転職検討者に向けた CAREER シリーズ。原稿の正本は sdb-course の `scripts/career_intro.py`（無料の「宇宙業界の仕事入門」6ステップ。数字は出典を確かめ済み）。手本は `video/career-s3/script.yaml` と `figures/career-s3.yaml`（絵の図）。

1. `video/career-*/` を見て、まだ台本の無いステップを選ぶ（s3 → s1 → s2 → s4 → s5 → s6。s3 の対応表がいちばん「自分の経験は通用するか」（課題5）に答えるので先）。1回に1本。全部あれば作らず報告して終わる
2. `patterns/outputs/video_learnings.md` を読む。そのステップの本文・練習問題・説明させる問い・出典を読む。**台本の事実はそこにあるものだけ**（数字・会社の名前・求人の数を足さない）
3. `video/career-<ステップ>/script.yaml` を書く。決まり：
   - `series: CAREER`、`kicker: 宇宙業界の仕事入門`、`scene: 2`、`issue:`（対応表のステップは 5、ほかは中身に合わせる）、`playlist: 宇宙業界の仕事入門（転職を考えている方へ・無料）`
   - `release:` は、今ある career の台本のいちばん遅い release から3〜4日後（週2本。火曜と金曜）
   - 題名（`yt_title`）は頭に「宇宙業界に転職」か「宇宙業界の仕事」。40字前後。`tags` に persona.md の場面2の SEO の言葉
   - **図は絵で描く**（`type: illust`。手本は `figures/career-s3.yaml`）。`python scripts/figures.py career-<ステップ>` で作って1枚ずつ見て直し、`python scripts/verify_script.py --art video/career-<ステップ>/script.yaml` を通す
   - 場面：表紙（読み手の困りごとの問い）→ この動画で押さえること → 本文の要点（図2枚以上）→ 練習問題（そのステップの4択から1問）→ 正解と理由 → 宿題（そのステップの「自分の言葉で説明してください」）→ cta（`career/intro/<ステップ>/`）
   - サムネイル：`thumb_a`・`thumb_b`・`thumb_note` と `thumb_chat`（手本は `video/career-s3/script.yaml`。台本にある事実だけ。`patterns/outputs/video.md` の4）
   - cta の credits の1行目は「表は目安です。転職や採用を約束するものではありません」。「転職できる」「採用される」「年収が上がる」は書かない。特定の会社を勧めない
4. `python scripts/verify_script.py` と `python scripts/video.py career-<ステップ> --slides` で文字のはみ出しを見る
5. 別の目の点検：サブエージェントに台本と、そのステップの本文・出典だけを渡し、`patterns/outputs/video_review.md` で点検させる。A（事実）は全部直す
6. ブランチ `learn/<日付>-career` でプルリクエスト（自動マージの対象）。マージ後、release の日の見回りで日本語チャンネルに public で投稿される

## 「YouTube を改善して」と頼まれたら（毎週の自動実行「YouTube の改善」も同じ）

数字は `data/youtube/stats.json`（毎朝 yt-stats が更新）と `history.jsonl`。打ち手の一覧と、どの数字のときにどれを打つかは `patterns/outputs/video_playbook.md`。打った手の記録は `data/youtube/actions.jsonl`（YouTube 側を直した記録は yt-update が `changes.jsonl` に残す）。

1. stats.json の `channels.*.analytics` を見る。「取得」でなければ、再生数・高評価だけで判断し、報告にその理由を書く
2. **前の手の結果を見る**：actions.jsonl で `check_after` を過ぎ、まだ `result` の無い行について、前と後の数字を比べる。効いたこと・効かなかったことを `patterns/outputs/video_learnings.md` に足し（根拠の数字を添える。弱いものは「仮」）、actions.jsonl に `result` を付けた行を追記する
3. **見立て**：video_playbook.md の「判断の決まり」で、公開から7日以上・再生20回以上の動画を同じ種類の中で比べ、各動画とチャンネルに当たる「合図」を洗い出す（検索の言葉 search_terms_28d、視聴維持の要所 retention、流入元 traffic_28d、登録者の増加、返信していないコメント）
4. **打ち手を選んで実行する**（1本に1つ。28日以内に手を打った動画は触らない）
   - 「自動」の手：週に8本まで。直してよいのは、台本の `yt_title`・`thumb`・summary・`links`、`description.txt`、まだ投稿していない台本の `release` だけ。投稿済みの動画の中身（ナレーション、場面）は直さない
   - 「次の台本」の手：`video_learnings.md` に決まりとして足す（台本を書くタスクが読む）
   - 「人」の手：報告で佐藤さんに頼む（1回に3件まで。どの動画の、Studio のどこで、何をするか）。コメントへの返信は自動ではしない
   - 「提案」の手（講座のページへの動画の貼り付け）：合図が2週続いたら、報告で1行だけ提案する
   - 打った手は、すべて actions.jsonl に1行ずつ書く（形は video_playbook.md）
5. 合格の保証、「公式」と紛らわしい言い方、釣りの題名（中身と違う題名）は使わない。事実は変えない
6. ブランチ `learn/<日付>-yt` でプルリクエスト（自動マージの対象）。マージされると yt-update が YouTube 側の題名・説明・サムネイルを直す
7. 報告：打った手（番号・動画・合図の数字を1行ずつ）、前の手の結果、足した学び、佐藤さんへの依頼（あれば）、数字の取れ具合

## 「note を改善して」と頼まれたら（毎週の自動実行「note の改善」も同じ）

打ち手の一覧と、どの数字でどれを打つかは `patterns/outputs/note_playbook.md`。数字は `data/note/stats.json` と `history.jsonl`（毎朝 note-stats が公開の数字を、Mac の投稿のついでに閲覧数を集める）。打った手の記録は `data/note/actions.jsonl`、学びは `patterns/outputs/note_learnings.md`。

1. stats.json を読む。閲覧数（pv）が無ければ、スキ・コメント・フォロワーだけで判断し、報告にそう書く
2. 公開から7日以上の記事を、同じシリーズ（時事解説・ユースケース・市場レポート）の中で比べ、playbook の合図に当てはまる記事を選ぶ
3. 投稿済みの記事に打つ手（題名・見出し画像・冒頭・リンクの画像）は、`data/note/updates.json` に足す。Mac の投稿のついでに note 側が直る。週に8本まで。actions.jsonl で28日以内に手を打った記事は触らない
4. 見出し画像を作り直すときは、その記事の `figures.html` の `thumbnail` を直して `note_figs.py` で作り直す（figures.html の無い古い記事は、`patterns/outputs/note_figures.md` で新しく作る）
5. 28日以上前の手の前と後を比べ、効いたこと・効かなかったことを note_learnings.md に足す（根拠の数字を添える。弱いものは「仮」）
6. 事実を変えない。中身と違う釣りの題名、特定の事業者を勧める言い方は使わない
7. ブランチ `note/<日付>-improve` でプルリクエスト（自動マージの対象）

## 公開前の点検（どの記事にも共通）

記事を書いたら、プルリクエストを出す前に必ず実行する。点検は緩め。主軸は**マーケティング効果**（`patterns/style.md` の4項目）。

1. `python scripts/verify.py <書いた記事のファイル>` を実行する
2. 「止める」が出たら、直してからやり直す。止まるのは、書きかけ・崩れる記法と、マーケティングの4項目を1つ以下しか満たさない記事だけ
3. 「マーケティング点検 n/4」の印が出たら、足りない項目を直して 4/4 にする（冒頭の結論、具体的な数字、持ち帰れる行動、具体的な題名）
4. 残った「印」（出典の形の崩れ、出典の番号がない数字など）は、気づいた範囲で直す。直せなくても公開は止めない
5. 「印」の一覧を、プルリクエストの説明欄に貼る
6. note に出す記事（ユースケース集、市場レポート、時事解説）は、note用のフォルダに `patterns/outputs/sns.md` の型で `sns.md` も作る。**講座の章は note に出さないので不要**

プルリクエストでは、同じ点検が自動で動く（`.github/workflows/check.yml`）。失敗していたら直す。

## 守ること

- 題名の軸（2026-12-19 佐藤さんの決定）：note・YouTube・サイトの記事の題名は「衛星データ」を軸にし、中身に AI があれば「衛星データ×AI」にする。「衛星データ × AI」の記事・動画を増やす（note は plan の `axis: ai`、事例・講義の動画は AI の事例を先に）。中身に AI が無いのに AI を入れない。本体は `patterns/persona.md` の「題名の軸」

- 出典のない数字、仕様、金額、事例を書かない。確認できなければ書かない（2026-12-13 佐藤さんの決定。本文に【要確認】などの印を付けない。「要確認」の節も作らない。確かめきれなかった点は、書かずにプルリクエストの説明欄に書く）
- `material` に書かれた現場のメモは、最優先の素材として使う。書かれていない事例を作らない
- 変わりやすい値は `_variables.yml` に置き、本文では `{{< var ... >}}` で参照する
- 特定の事業者やサービスを勧めない
- 他者の資料の文章や図をそのまま使わない
- 公開されている金額（官公庁の事業費、公式サイトの料金、発表された契約額）は、出典、年度、条件を添えて書いてよい。見積もり、非公開の価格表、有料の報告書の中身、顧客名、会員の情報は書かない（公開リポジトリのため）
- main に直接書き込まない。必ずプルリクエストにする

## 頼まれ方の例

- 「survey の未作成の章を2つ作って」
- 「survey-subsidence を infra_owner 向け、overview の深さで作り直して」
- 「survey-road-slope-screening から研修スライドとワークブックを作って」
- 「survey-subsidence の図を増やして」→ `figures/survey-subsidence.yaml` に足す
- 「デザインを変えて」→ `design/` の3ファイル（PDF、サイト）と `scripts/figures.py`（図）の色をそろえて直す
- 「example-custom の講座を1冊にまとめて」→ `python scripts/build.py course example-custom`
- 「新しい分野（水道）の章立てを提案して」→ `syllabus/water.yaml` と `courses/water.yaml` の案を出す
