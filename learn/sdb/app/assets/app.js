// 講座サイトの表示エンジン。
// course.js（講座の目次）と chapters/chNN.js（章のデータ）を読み、
// #/ で講座トップ、#/ch01 のように章を表示する。サーバ不要の静的サイト。
(function(){
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;"}[c]));
const S = n => `<span class="src">[${n}]</span>`;
const KEYS = ["A","B","C","D"];
const SUMMARY_KEY = "sdb-prep-summary-v1";
const FULL_TITLE = () => COURSE.subtitle ? `${COURSE.title}（${COURSE.subtitle}）` : COURSE.title;
const chapters = {};      // 読み込み済みの章
const mocks = {};         // 読み込み済みの模擬試験
let ch = null, st = null, timer = null;

const load = (k, d) => { try { return JSON.parse(localStorage.getItem(k) || "null") || d; } catch(e) { return d; } };
const store = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch(e) {} };
const save = () => { store(ch.storageKey, st); saveSummary(); };
function saveSummary(){
  const sum = load(SUMMARY_KEY, {});
  const n = ch.steps.length, d = ch.steps.filter(s => st.done[s.id]).length;
  const ts = ch.steps.filter(x => x.kind === "test"), lasts = ts.map(x => ((st.tests || {})[x.id] || {}).last);
  const last = lasts.every(v => v !== undefined && v !== null) ? lasts.reduce((a, b) => a + b, 0) : undefined;
  sum[ch.id] = {pct: Math.round(d / n * 100), last, total: ch.test.length};
  store(SUMMARY_KEY, sum);
}

window.SDB = { $, esc, S, registerChapter: c => { raw[c.id] = c; }, extendChapter: (id, fn) => { (exts[id] = exts[id] || []).push(fn); }, registerMock: m => { mocks[m.id] = m; }, complete: id => complete(id) };

// ---- 章の中のチャプター（CH）。chapters/parts.js の分け方で、ステップの並びを「CHごとのステップ＋CHテスト」に組み替える ----
function applyParts(c){
  const P = (window.SDB_PARTS || {})[c.id];
  if (!P || c.parts) return c;
  const byId = {}; c.steps.forEach(s => byId[s.id] = s);
  const tf = c.steps.filter(s => s.kind === "tf"), steps = [];
  P.forEach((p, k) => {
    p.steps.forEach(id => { if (byId[id]) steps.push(Object.assign({}, byId[id], {part:k})); });
    if (k === (P.findIndex(x => x.tf) >= 0 ? P.findIndex(x => x.tf) : P.length - 1)) tf.forEach(s => steps.push(Object.assign({}, s, {part:k})));
    const qs = p.test.map(n => n - 1).filter(i => c.test[i]);
    steps.push({id:`test${k + 1}`, kind:"test", part:k, qs, min:Math.max(3, Math.round(qs.length * 1.2)), title:`CH${c.no}-${k + 1} のテスト（${qs.length}問）`});
  });
  return Object.assign({}, c, {steps, parts:P});
}
const partLabel = k => `CH${ch.no}-${k + 1}`;

// ---- 章ファイルの読み込み（script タグなので file:// でも動く） ----
const raw = {}, exts = {};
// 追加CHのファイル（course.js の extra）は、本体のあとに読み込んで、ステップ・テスト・出典を後ろにつなぐ。
// 追加ファイルの中の出典番号は、そのファイルの中で1から数え、x.S(n) で本体の続きの番号に直す。
function mergeExt(c){
  (exts[c.id] || []).forEach(fn => {
    const off = (c.sources || []).length;
    const a = fn({ S: n => S(n + off), base: c });
    c = Object.assign({}, c, {
      steps: [...c.steps, ...(a.steps || [])], test: [...(c.test || []), ...(a.test || [])],
      sources: [...(c.sources || []), ...(a.sources || [])], figures: Object.assign({}, c.figures || {}, a.figures || {}),
      glossary: [...(c.glossary || []), ...(a.glossary || [])], free: [...(c.free || []), ...(a.free || [])]
    });
  });
  return c;
}
function loadScript(src){
  return new Promise((ok, ng) => { const s = document.createElement("script"); s.src = src; s.onload = ok; s.onerror = ng; document.head.appendChild(s); });
}
function loadChapter(id){
  if (chapters[id]) return Promise.resolve(chapters[id]);
  const meta = COURSE.chapters.find(c => c.id === id);
  if (!meta || !meta.file) return Promise.reject(new Error("not found"));
  return [meta.file, ...(meta.extra || [])].reduce((p, f) => p.then(() => loadScript(f)), Promise.resolve()).then(() => {
    if (!raw[id]) throw new Error("not registered");
    return chapters[id] = applyParts(mergeExt(raw[id]));
  });
}

// ---- ルーティング ----
function route(){
  clearInterval(timer);
  const id = (location.hash.match(/^#(ch\d+)$/) || [])[1];
  const pg = (location.hash.match(/^#(about|privacy|external)$/) || [])[1];
  if (pg) return renderPage(pg);
  if (/^#glossary/.test(location.hash)) return renderGlossary();
  if (location.hash === "#quiz") return renderQuiz();
  if (/^#buy\//.test(location.hash) && window.SDB_HOOKS && SDB_HOOKS.buy) return SDB_HOOKS.buy(decodeURIComponent(location.hash.slice(5)));
  const mk = location.hash.match(/^#exam(?:\/(\d+))?$/);
  if (mk) return renderMock(mk[1] ? +mk[1] : 0);
  if (!id) return renderHome();
  loadChapter(id).then(c => {
    ch = c;
    st = Object.assign({cur:0, done:{}, ans:{}, tf:{}, test:null, wrong:[]}, load(c.storageKey, {}));
    document.title = `${c.no ? `第${c.no}章 ` : ""}${c.title}｜${FULL_TITLE()}`;
    render(); window.scrollTo(0, 0);
  }).catch(() => { location.hash = ""; });
}
window.addEventListener("hashchange", route);

// ---- 講座トップ ----
// 第3〜11章と模擬試験は、新しいサイト（会員プラン）へ移した
const NEW_SITE = "https://spacify-jp.github.io/sdb-course/courses/sdb/";
function card(c){
  const s = load(SUMMARY_KEY, {})[c.id] || {}, open = !!c.file || !!(c.mocks && c.mocks.length);
  return `<li class="chcard ${open ? "" : "soon"} ${c.kind === "exam" ? "exam" : ""}">
    <div class="chno">${c.kind === "exam" ? "模擬試験" : (c.intro ? "はじめに" : "第" + c.no + "章")}</div>
    <div class="chbody"><h3>${esc(c.title)}</h3>
     ${open ? `<div class="chprog"><div class="track"><div class="fill" style="width:${s.pct || 0}%"></div></div><span class="pct">${s.pct || 0}%</span></div>
       ${s.last !== undefined && s.last !== null ? `<div class="chskill">章末テスト 前回 ${s.last} / ${s.total} 問</div>` : ""}` : (c.moved ? `<div class="chskill"><a href="${NEW_SITE}">新しいサイトの会員プランで読めます →</a></div>` : `<div class="chskill">準備中</div>`)}
     <details class="chtoc"><summary>この章で学ぶこと</summary>
      <ol>${c.sections.map(x => `<li>${esc(x)}</li>`).join("")}</ol>
      ${c.keywords.length ? `<div class="chips">${c.keywords.map(k => `<span class="chip">${esc(k)}</span>`).join("")}</div>` : ""}
     </details>
    </div>
    ${open ? `<a class="btn ${s.pct ? "" : "warm"}" href="#${c.id}">${s.pct ? (s.pct === 100 ? "復習する" : "続きから") : "始める"}</a>` : ""}
  </li>`;
}
function renderHome(){
  document.title = FULL_TITLE();
  document.body.dataset.view = "home";
  $("#crumb").innerHTML = `<b>${esc(COURSE.title)}</b>`;
  $("#prog").hidden = true;
  const sum = load(SUMMARY_KEY, {});
  const ready = COURSE.chapters.filter(c => c.file);
  const avg = ready.length ? Math.round(ready.reduce((a, c) => a + ((sum[c.id] || {}).pct || 0), 0) / COURSE.chapters.length) : 0;
  $("#nav").innerHTML = "";
  $("#view").innerHTML = `<div class="notice">${COURSE.disclaimer}</div>
   <div class="eyebrow">COURSE</div><h1>${esc(COURSE.title)}</h1>${COURSE.subtitle ? `<p class="subtitle">${esc(COURSE.subtitle)}</p>` : ""}
   <div class="prose"><p class="lead">${esc(COURSE.lead)}</p></div>
   ${window.QUIZ ? `<div class="starter"><div><b>まず10問で、今の力を確かめる</b><span>6科目から1問ずつ以上。結果から、どの章から始めるとよいかを案内します（約5分・無料）</span></div><a class="btn warm" href="#quiz">10問力試し</a><a class="btn ghost" href="#glossary">用語集（${(window.GLOSSARY || []).length}語）</a></div>` : ""}
   <div class="meta"><span>全${COURSE.chapters.filter(c => c.kind !== "exam").length}章＋模擬試験</span><span>シラバス6科目を網羅</span><span>公開中 ${ready.length}章</span><span>講座全体の進み具合 ${avg}%</span></div>
   ${COURSE.chapters.some(c => c.intro) ? `<section class="subj"><div class="subj-head"><span class="subj-no">入口</span><div><h2>まずは全体をつかむ</h2><p>目標：衛星と衛星データの全体像を、ひとつの地図として説明できる</p></div></div><ol class="chlist">${COURSE.chapters.filter(c => c.intro).map(card).join("")}</ol></section>` : ""}
   ${COURSE.subjects.map(sj => `<section class="subj"><div class="subj-head"><span class="subj-no">科目${sj.no}</span><div><h2>${esc(sj.title)}</h2><p>目標：${esc(sj.goal)}</p></div></div>
     <ol class="chlist">${COURSE.chapters.filter(c => c.subject === sj.no).map(card).join("")}</ol></section>`).join("")}
   <section class="subj"><ol class="chlist">${COURSE.chapters.filter(c => !c.subject && !c.intro).map(card).join("")}</ol></section>
   <p class="note">学習の記録は、このブラウザの中だけに保存され、運営者には送られません。<a href="#privacy">プライバシーポリシー</a></p>`;
}
function renderPage(name){
  const pg = (window.PAGES || {})[name];
  if (!pg) { location.hash = ""; return; }
  document.title = `${pg.title}｜${FULL_TITLE()}`;
  document.body.dataset.view = "home";
  $("#crumb").innerHTML = `<a href="#home">${esc(COURSE.title)}</a><b>${esc(pg.title)}</b>`;
  $("#prog").hidden = true; $("#nav").innerHTML = "";
  $("#view").innerHTML = `<div class="eyebrow">ABOUT</div><h1>${esc(pg.title)}</h1><div class="prose legal">${pg.html(COURSE.site || {})}</div>
    <div class="actions"><a class="btn ghost" href="#home">← 講座トップへ</a></div>`;
  const clr = $("#clear-data");
  if (clr) clr.onclick = () => {
    try { Object.keys(localStorage).filter(k => k.startsWith("sdb-")).forEach(k => localStorage.removeItem(k)); } catch(e) {}
    $("#clear-msg").textContent = "このブラウザに保存された学習記録を消しました。";
  };
  window.scrollTo(0, 0);
}
function renderGlossary(){
  const G = window.GLOSSARY || [];
  document.title = `用語集｜${FULL_TITLE()}`;
  document.body.dataset.view = "home";
  $("#crumb").innerHTML = `<a href="#home">${esc(COURSE.title)}</a><b>用語集</b>`;
  $("#prog").hidden = true; $("#nav").innerHTML = "";
  const chOf = id => COURSE.chapters.find(c => c.id === id) || {};
  const item = g => { const c = chOf(g.ch); return `<li class="gl" id="g-${encodeURIComponent(g.term)}" data-t="${esc(g.term + " " + g.summary)}"><b>${esc(g.term)}</b><p>${esc(g.summary)}</p>
    <span class="gl-ch">${c.file ? `<a href="#${c.id}">第${c.no}章 ${esc(c.title)} で学ぶ →</a>` : `第${c.no}章 ${esc(c.title)}（準備中）`}</span></li>`; };
  $("#view").innerHTML = `<div class="eyebrow">GLOSSARY</div><h1>用語集</h1>
    <div class="prose"><p class="lead">シラバスのキーワード${G.length}語を、一言で説明します。くわしくは各章で学べます。</p></div>
    <input class="gl-search" id="glq" type="search" placeholder="用語をさがす（例：SAR、軌道、補正）" aria-label="用語をさがす">
    ${COURSE.subjects.map(sj => { const list = G.filter(g => chOf(g.ch).subject === sj.no); return list.length ? `<section class="gl-sec"><h2><span class="subj-no">科目${sj.no}</span> ${esc(sj.title)}</h2><ul class="gl-list">${list.map(item).join("")}</ul></section>` : ""; }).join("")}
    <p class="note" id="gl-none" hidden>見つかりませんでした。</p>
    <div class="actions"><a class="btn ghost" href="#home">← 講座トップへ</a><a class="btn warm" href="#quiz">10問力試し</a></div>`;
  $("#glq").oninput = e => { const q = e.target.value.trim().toLowerCase(); let n = 0;
    document.querySelectorAll(".gl").forEach(li => { const hit = !q || li.dataset.t.toLowerCase().includes(q); li.hidden = !hit; if (hit) n++; });
    document.querySelectorAll(".gl-sec").forEach(sec => sec.hidden = !sec.querySelector(".gl:not([hidden])"));
    $("#gl-none").hidden = n > 0; };
  const m = location.hash.match(/^#glossary\/(.+)$/);
  if (m) { const el = document.getElementById("g-" + m[1]); if (el) { el.classList.add("hl"); el.scrollIntoView({block:"center"}); return; } }
  window.scrollTo(0, 0);
}
const QUIZ_KEY = "sdb-quiz-v1";
let qz = null;
function renderQuiz(){
  const Q = window.QUIZ || [];
  if (!Q.length) { location.hash = ""; return; }
  document.title = `10問力試し｜${FULL_TITLE()}`;
  document.body.dataset.view = "home";
  $("#crumb").innerHTML = `<a href="#home">${esc(COURSE.title)}</a><b>10問力試し</b>`;
  $("#prog").hidden = true; $("#nav").innerHTML = "";
  qz = {at:0, picks:{}};
  const last = load(QUIZ_KEY, null);
  $("#view").innerHTML = `<div class="eyebrow">CHECK</div><h1>10問力試し</h1>
    <div class="prose"><p class="lead">シラバスの6科目から${Q.length}問。答えると、科目ごとの結果と、どの章から始めるとよいかが出ます。目安は約5分です。</p>
    <p>答えはこのブラウザの中だけに保存され、運営者には送られません。</p></div>
    ${last ? `<p class="note">前回の結果：${last.n} / ${last.total} 問（${esc(last.at.slice(0,10))}）</p>` : ""}
    <div class="actions"><button class="btn warm" id="qz-go">始める</button><a class="btn ghost" href="#home">← 講座トップへ</a></div>`;
  $("#qz-go").onclick = quizQ;
  window.scrollTo(0, 0);
}
function quizQ(){
  const Q = window.QUIZ, q = Q[qz.at];
  const sj = COURSE.subjects.find(s => s.no === q.subject) || {};
  $("#view").innerHTML = `<div class="eyebrow">QUESTION ${qz.at + 1} / ${Q.length}</div>
    <div class="q"><div class="q-head">科目${q.subject}　${esc(sj.title || "")}</div><p class="q-text">${esc(q.q)}</p>
    <div class="choices">${q.choices.map((c, k) => `<button class="ch" data-k="${k}"><span class="k">${KEYS[k]}</span><span>${esc(c.t)}</span></button>`).join("")}</div></div>`;
  document.querySelectorAll("#view .ch").forEach(b => b.onclick = () => {
    qz.picks[qz.at] = +b.dataset.k; qz.at++;
    if (qz.at < Q.length) { quizQ(); window.scrollTo({top:0, behavior:"smooth"}); } else quizResult();
  });
}
function quizResult(){
  const Q = window.QUIZ;
  const rows = Q.map((q, i) => ({q, a:qz.picks[i], ok:!!(q.choices[qz.picks[i]] || {}).ok}));
  const n = rows.filter(r => r.ok).length;
  store(QUIZ_KEY, {n, total:Q.length, at:new Date().toISOString()});
  const bySj = COURSE.subjects.map(sj => { const r = rows.filter(x => x.q.subject === sj.no); return {sj, n:r.filter(x => x.ok).length, t:r.length}; }).filter(x => x.t);
  const weak = rows.filter(r => !r.ok).map(r => r.q.ch);
  const firstWeak = weak.map(id => COURSE.chapters.find(c => c.id === id)).find(c => c);
  const free = null;
  const rec = firstWeak ? `<p>まずは<b>第${firstWeak.no}章「${esc(firstWeak.title)}」</b>から始めるのがおすすめです。${firstWeak.file ? "" : "（この章は準備中です）"}</p>` : `<p>全問正解です。章末テストで、細かいところまで確かめましょう。</p>`;
  $("#view").innerHTML = `<div class="eyebrow">RESULT</div><h1>${n} / ${Q.length} 問 正解</h1>
    <div class="prose">${rec}${free ? `<p>無料で全文を読める<a href="#${free.id}">第${free.no}章「${esc(free.title)}」</a>で、講座の進め方を試せます。</p>` : ""}</div>
    <table class="qz-tbl"><thead><tr><th>科目</th><th>正解</th></tr></thead><tbody>${bySj.map(x => `<tr><td>科目${x.sj.no}　${esc(x.sj.title)}</td><td>${x.n} / ${x.t}</td></tr>`).join("")}</tbody></table>
    <ol class="rev">${rows.map(r => { const c = COURSE.chapters.find(x => x.id === r.q.ch) || {}; const ci = r.q.choices.findIndex(x => x.ok); return `<li><span class="mk ${r.ok ? "ok" : "ng"}">${r.ok ? "○" : "✕"}</span>${esc(r.q.q)}
      <details ${r.ok ? "" : "open"}><summary>解説</summary>
      <p>あなたの答え：${KEYS[r.a]}　${esc(r.q.choices[r.a].t)}<br>${esc(r.q.choices[r.a].why)}</p>
      ${r.ok ? "" : `<p>正解：${KEYS[ci]}　${esc(r.q.choices[ci].t)}<br>${esc(r.q.choices[ci].why)}</p>`}
      <p>${c.file ? `<a href="#${c.id}">第${c.no}章で学ぶ →</a>` : `第${c.no}章「${esc(c.title || "")}」で扱います（準備中）`}</p></details></li>`; }).join("")}</ol>
    <div class="actions"><button class="btn ghost" id="qz-again">もう一度解く</button><a class="btn" href="#home">講座トップへ</a></div>`;
  $("#qz-again").onclick = () => { qz = {at:0, picks:{}}; quizQ(); };
  window.scrollTo(0, 0);
}


// ---- 模擬試験（#exam で回の一覧、#exam/1 で第1回） ----
const MOCK_KEY = "sdb-mock-v1";
let mx = null;
function examMeta(){ return COURSE.chapters.find(c => c.kind === "exam") || {}; }
function loadMock(n){
  const id = "mock" + n, f = (examMeta().mocks || [])[n - 1];
  if (mocks[id]) return Promise.resolve(mocks[id]);
  if (!f) return Promise.reject(new Error("not found"));
  return new Promise((ok, ng) => { const s = document.createElement("script"); s.src = f; s.onload = () => mocks[id] ? ok(mocks[id]) : ng(new Error("not registered")); s.onerror = ng; document.head.appendChild(s); });
}
function mockFrame(title){
  document.body.dataset.view = "home";
  $("#crumb").innerHTML = `<a href="#home">${esc(COURSE.title)}</a><b>${esc(title)}</b>`;
  $("#prog").hidden = true; $("#nav").innerHTML = "";
}
function renderMock(n){
  const em = examMeta(), list = em.mocks || [];
  if (!list.length) { location.hash = ""; return; }
  if (!n) {
    document.title = `模擬試験｜${FULL_TITLE()}`; mockFrame("模擬試験");
    const rec = load(MOCK_KEY, {});
    $("#view").innerHTML = `<div class="eyebrow">MOCK EXAM</div><h1>${esc(em.title)}</h1>
      <div class="prose"><p class="lead">本番と同じ4択で、6科目から50問を60分で解きます。終わると、科目ごとの正答率と、見直すとよい章が出ます。</p>
      <p>1回目で弱いところを見つけて章を復習し、2回目で仕上がりを確かめる使い方を想定しています。答えはこのブラウザの中だけに保存されます。</p></div>
      <ol class="rev">${list.map((f, i) => { const r = rec["mock" + (i + 1)]; return `<li><b>第${i + 1}回</b>　${r ? `前回 ${r.n} / ${r.total} 問（${esc(r.at.slice(0, 10))}）` : "未受験"}
        <div class="actions"><a class="btn ${r ? "ghost" : "warm"}" href="#exam/${i + 1}">${r ? "もう一度解く" : "始める"}</a></div></li>`; }).join("")}</ol>
      <div class="actions"><a class="btn ghost" href="#home">← 講座トップへ</a></div>`;
    window.scrollTo(0, 0); return;
  }
  loadMock(n).then(m => {
    document.title = `${m.title}｜${FULL_TITLE()}`; mockFrame(m.title);
    $("#view").innerHTML = `<div class="eyebrow">MOCK EXAM ${n}</div><h1>${esc(m.title)}</h1>
      <div class="prose"><p class="lead">${m.questions.length}問・${m.minutes}分。時間になると自動で採点します。</p>
      <p>問題は前後に行き来でき、迷った問題には印をつけておけます。途中でページを離れると、最初からになります。</p></div>
      <div class="actions"><button class="btn warm" id="mx-go">始める（${m.minutes}分）</button><a class="btn ghost" href="#exam">← 模擬試験の一覧へ</a></div>`;
    $("#mx-go").onclick = () => { mx = {m, n, at:0, picks:{}, flag:{}, end:Date.now() + m.minutes * 60000, sure:false}; clearInterval(timer); timer = setInterval(mockTick, 1000); mockQ(); };
    window.scrollTo(0, 0);
  }).catch(() => { location.hash = "#exam"; });
}
function mockLeft(){ return Math.max(0, Math.round((mx.end - Date.now()) / 1000)); }
function mockTick(){
  const t = mockLeft(), el = document.getElementById("mx-time");
  if (el) el.textContent = `残り ${Math.floor(t / 60)}分${String(t % 60).padStart(2, "0")}秒`;
  if (!t) mockGrade();
}
function mockQ(){
  const Q = mx.m.questions, q = Q[mx.at], sj = COURSE.subjects.find(s => s.no === q.subject) || {};
  const answered = Object.keys(mx.picks).length;
  $("#view").innerHTML = `<div class="eyebrow">QUESTION ${mx.at + 1} / ${Q.length}　<span id="mx-time"></span></div>
    <div class="q"><div class="q-head">科目${q.subject}　${esc(sj.title || "")}</div><p class="q-text">${esc(q.q)}</p>
    <div class="choices">${q.choices.map((c, k) => `<button class="ch ${mx.picks[mx.at] === k ? "sel" : ""}" data-k="${k}" aria-pressed="${mx.picks[mx.at] === k}"><span class="k">${KEYS[k]}</span><span>${esc(c.t)}</span></button>`).join("")}</div></div>
    <div class="actions"><button class="btn ghost" id="mx-prev" ${mx.at ? "" : "disabled"}>← 前へ</button>
      <button class="btn ghost" id="mx-flag">${mx.flag[mx.at] ? "印を外す" : "あとで見直す印"}</button>
      <button class="btn" id="mx-next">${mx.at + 1 < Q.length ? "次へ →" : "最初の問題へ"}</button></div>
    <div class="mx-grid" aria-label="問題の一覧">${Q.map((_, i) => `<button class="${i === mx.at ? "cur" : ""} ${mx.picks[i] !== undefined ? "done" : ""} ${mx.flag[i] ? "flag" : ""}" data-i="${i}">${i + 1}</button>`).join("")}</div>
    <p class="note">答えた問題 ${answered} / ${Q.length}</p>
    <div class="actions"><button class="btn warm" id="mx-end">${mx.sure ? `本当に採点する（未回答 ${Q.length - answered} 問）` : "採点する"}</button></div>`;
  mockTick();
  document.querySelectorAll("#view .ch").forEach(b => b.onclick = () => { mx.picks[mx.at] = +b.dataset.k; mx.sure = false; mockQ(); });
  document.querySelectorAll(".mx-grid button").forEach(b => b.onclick = () => { mx.at = +b.dataset.i; mx.sure = false; mockQ(); window.scrollTo(0, 0); });
  $("#mx-prev").onclick = () => { mx.at--; mx.sure = false; mockQ(); window.scrollTo(0, 0); };
  $("#mx-next").onclick = () => { mx.at = (mx.at + 1) % Q.length; mx.sure = false; mockQ(); window.scrollTo(0, 0); };
  $("#mx-flag").onclick = () => { mx.flag[mx.at] = !mx.flag[mx.at]; mockQ(); };
  $("#mx-end").onclick = () => { if (mx.sure) mockGrade(); else { mx.sure = true; mockQ(); } };
}
function mockGrade(){
  clearInterval(timer);
  const Q = mx.m.questions, used = mx.m.minutes * 60 - mockLeft();
  const rows = Q.map((q, i) => ({q, a:mx.picks[i], ok:mx.picks[i] !== undefined && !!q.choices[mx.picks[i]].ok}));
  const n = rows.filter(r => r.ok).length;
  const bySj = COURSE.subjects.map(sj => { const r = rows.filter(x => x.q.subject === sj.no); return {sj, n:r.filter(x => x.ok).length, t:r.length}; }).filter(x => x.t);
  const byCh = {}; rows.forEach(r => { const b = byCh[r.q.ch] = byCh[r.q.ch] || {n:0, t:0}; b.t++; if (r.ok) b.n++; });
  const weak = Object.entries(byCh).map(([id, b]) => ({c:COURSE.chapters.find(x => x.id === id), rate:b.n / b.t, ...b})).filter(x => x.c && x.rate < 0.7).sort((a, b) => a.rate - b.rate);
  const rec = load(MOCK_KEY, {}); rec["mock" + mx.n] = {n, total:Q.length, at:new Date().toISOString(), sec:used}; store(MOCK_KEY, rec);
  document.title = `${mx.m.title} 結果｜${FULL_TITLE()}`;
  $("#view").innerHTML = `<div class="eyebrow">RESULT</div><h1>${n} / ${Q.length} 問 正解（${Math.round(n / Q.length * 100)}%）</h1>
    <p class="note">かかった時間 ${Math.floor(used / 60)}分${used % 60}秒</p>
    <table class="qz-tbl"><thead><tr><th>科目</th><th>正解</th><th>正答率</th></tr></thead><tbody>${bySj.map(x => `<tr><td>科目${x.sj.no}　${esc(x.sj.title)}</td><td>${x.n} / ${x.t}</td><td>${Math.round(x.n / x.t * 100)}%</td></tr>`).join("")}</tbody></table>
    <div class="prose">${weak.length ? `<p>正答率が7割に届かなかった章です。低い順に見直すと効率よく伸ばせます。</p><ul>${weak.map(w => `<li>${w.c.file ? `<a href="#${w.c.id}">第${w.c.no}章「${esc(w.c.title)}」</a>` : `第${w.c.no}章「${esc(w.c.title)}」`}　${w.n} / ${w.t} 問</li>`).join("")}</ul>` : `<p>どの章も7割以上できています。間違えた問題の解説だけ確かめておきましょう。</p>`}</div>
    <ol class="rev">${rows.map(r => { const c = COURSE.chapters.find(x => x.id === r.q.ch) || {}; const ci = r.q.choices.findIndex(x => x.ok); return `<li><span class="mk ${r.ok ? "ok" : "ng"}">${r.ok ? "○" : "✕"}</span>${esc(r.q.q)}
      <details ${r.ok ? "" : "open"}><summary>解説</summary>
      ${r.a === undefined ? "<p>未回答</p>" : `<p>あなたの答え：${KEYS[r.a]}　${esc(r.q.choices[r.a].t)}<br>${esc(r.q.choices[r.a].why)}</p>`}
      ${r.ok ? "" : `<p>正解：${KEYS[ci]}　${esc(r.q.choices[ci].t)}<br>${esc(r.q.choices[ci].why)}</p>`}
      <p>${c.file ? `<a href="#${c.id}">第${c.no}章で復習する →</a>` : `第${c.no || ""}章で扱います`}</p></details></li>`; }).join("")}</ol>
    <div class="actions"><a class="btn ghost" href="#exam">模擬試験の一覧へ</a><a class="btn" href="#home">講座トップへ</a></div>`;
  window.scrollTo(0, 0);
}

function renderFooter(){
  const f = $("#foot"); if (!f) return;
  f.innerHTML = `<nav><a href="#glossary">用語集</a><a href="#quiz">10問力試し</a><a href="#about">このサイトについて（非公式の注意書き）</a><a href="#privacy">プライバシーポリシー</a><a href="#external">外部送信について</a><a href="../../../index.html">Satellite to Decision のトップへ</a></nav>
    <p>${esc((COURSE.site || {}).operator || "")}　検定の運営団体とは関係のない、非公式の対策講座です。</p>`;
}
renderFooter();

// ---- 章の表示（第1章の作りをそのまま一般化） ----
function progress(){
  const n = ch.steps.length, d = ch.steps.filter(s => st.done[s.id]).length;
  const p = Math.round(d / n * 100);
  $("#fill").style.width = p + "%"; $("#pct").textContent = p + "%";
}
function renderNav(){
  $("#nav").innerHTML = `<a class="nav-i home" href="#home"><span class="dot">←</span><span class="t">講座トップ</span></a><div class="navlabel">ステップ</div>` + ch.steps.map((s, i) =>
    (ch.parts && s.part !== undefined && (i === 0 || ch.steps[i - 1].part !== s.part) ? `<div class="navlabel part">${partLabel(s.part)}　${esc(ch.parts[s.part].title)}</div>` : "") +
    `<button class="nav-i ${st.done[s.id] ? "done" : ""} ${s.kind === "test" ? "test" : ""}" data-i="${i}" ${i === st.cur ? 'aria-current="step"' : ""}>
      <span class="dot">${st.done[s.id] ? "✓" : (s.kind === "test" ? "T" : (ch.parts ? ch.steps.filter((x, j) => j <= i && x.part === s.part && x.kind !== "test").length : i + 1))}</span><span class="t">${esc(s.title)}</span></button>`).join("");
  $("#nav").querySelectorAll("button.nav-i").forEach(b => b.onclick = () => go(+b.dataset.i));
}
function go(i){ st.cur = Math.max(0, Math.min(ch.steps.length - 1, i)); save(); render(); window.scrollTo({top:0, behavior:"smooth"}); }
function complete(id){ st.done[id] = true; save(); progress(); renderNav(); }

// 1ステップの理解チェック（checks は配列。古い章の check 1問にも対応）。1問目の解答キーは従来どおりステップID
const checksOf = s => s.checks || (s.check ? [s.check] : []);
const checkId = (s, k) => k === 0 ? s.id : `${s.id}-${k + 1}`;
function choiceBlock(qid, q, mode){
  const a = st.ans[qid], answered = a !== undefined;
  const btns = q.choices.map((c, k) => {
    let cls = "";
    if (answered) cls = c.ok ? "ok" : (k === a ? "ng" : "dim");
    return `<button class="ch ${cls}" data-k="${k}" ${answered ? "disabled" : ""}><span class="k">${KEYS[k]}</span><span>${esc(c.t)}</span></button>`;
  }).join("");
  let fb = "";
  if (answered){
    const right = q.choices[a].ok, correct = q.choices.findIndex(c => c.ok);
    fb = `<div class="fb" role="status"><b class="${right ? "ok" : "ng"}">${right ? "正解です" : "惜しい。正解は " + KEYS[correct]}</b>
      <p class="why">${esc(q.choices[a].why)}</p>
      ${right ? "" : `<p class="why"><b>${KEYS[correct]}：</b>${esc(q.choices[correct].why)}</p>`}
      <ul class="others">${q.choices.map((c, k) => (k === a || k === correct) ? "" : `<li>${KEYS[k]}：${esc(c.why)}</li>`).join("")}</ul></div>`;
  }
  return `<div class="q" id="q-${qid}"><div class="q-head">${mode} <span class="q-tag">${q.tag}</span></div>
    <p class="q-text">${esc(q.q)}</p><div class="choices">${btns}</div>${fb}</div>`;
}
function bindChoices(qid, onAnswer){
  document.querySelectorAll(`#q-${qid} .ch`).forEach(b => b.onclick = () => { st.ans[qid] = +b.dataset.k; save(); onAnswer && onAnswer(); });
}
function figure(f){ return f ? `<figure><a class="zoom" href="${ch.figures[f[0]]}" target="_blank" rel="noopener"><img src="${ch.figures[f[0]]}" alt="${esc(f[1])}"></a><div class="zh">タップで拡大</div><figcaption>${esc(f[1])}</figcaption></figure>` : ""; }
function nav2(i, canNext){
  const last = i === ch.steps.length - 1;
  return `<div class="actions"><button class="btn ghost" id="prev" ${i === 0 ? "disabled" : ""}>← 前へ</button>
   ${last ? "" : `<button class="btn ${ch.steps[i + 1].kind === "test" ? "warm" : ""}" id="next">${canNext ? (ch.steps[i + 1].kind === "test" ? (ch.parts ? "CHのテストへ →" : "章末テストへ →") : "次へ →") : "答えずに次へ"}</button>`}</div>`;
}
function bindNav2(i){ const p = $("#prev"), n = $("#next"); if (p) p.onclick = () => go(i - 1); if (n) n.onclick = () => { if (!checksOf(ch.steps[i]).length) complete(ch.steps[i].id); go(i + 1); }; }

function render(){
  document.body.dataset.view = "chapter";
  $("#crumb").innerHTML = `<a href="#home">${esc(COURSE.title)}</a><b>${ch.no ? `第${ch.no}章 ` : ""}${esc(ch.title)}</b>`;
  $("#prog").hidden = false;
  renderNav(); progress();
  const i = st.cur, s = ch.steps[i];
  // 有料サイトでは、買っていない章の無料ステップ以外を購入の案内に差し替える（assets/buy.js）
  if (window.SDB_HOOKS && SDB_HOOKS.locked && SDB_HOOKS.locked(ch, s)) return SDB_HOOKS.renderLocked(ch, s, i);
  if (s.kind === "test") return renderTest();
  const inPart = ch.parts ? ch.steps.filter(x => x.part === s.part && x.kind !== "test") : null;
  const eyebrow = ch.parts ? `${partLabel(s.part)}　${esc(ch.parts[s.part].title)}<br>STEP ${inPart.indexOf(s) + 1} / ${inPart.length}` : `STEP ${i + 1} / ${ch.steps.length - 1}`;
  let html = `<div class="eyebrow">${eyebrow}</div><h2>${esc(s.title)}</h2>
   <div class="meta"><span>読む目安 約${s.min}分</span>${ch.skill ? `<span>測る力：${esc(ch.skill)}</span>` : ""}</div>
   <div class="prose"><p class="lead">${esc(s.lead)}</p>${s.body || ""}</div>${figure(s.fig)}`;
  const cks = checksOf(s);
  cks.forEach((q, k) => { html += choiceBlock(checkId(s, k), q, cks.length > 1 ? `練習問題 ${k + 1} / ${cks.length}` : "理解チェック"); });
  if (s.kind === "sim" && ch.interactive) html += ch.interactive.html();
  if (s.kind === "tf") html += tfHTML(s);
  const canNext = cks.every((_, k) => st.ans[checkId(s, k)] !== undefined);
  html += nav2(i, canNext);
  if (i === 0) html = `<div class="notice">${COURSE.disclaimer}</div>` + html;
  if (i === ch.steps.length - 2) html += srcHTML();
  if (ch.parts && i > 0 && ch.steps[i - 1].part !== s.part) html = `<div class="notice part-start"><b>${partLabel(s.part)}　${esc(ch.parts[s.part].title)}</b>　ここから${inPart.length}ステップ＋テストです。</div>` + html;
  $("#view").innerHTML = html;
  cks.forEach((_, k) => bindChoices(checkId(s, k), () => { if (cks.every((_, j) => st.ans[checkId(s, j)] !== undefined)) complete(s.id); const y = window.scrollY; render(); window.scrollTo(0, y); }));
  if (s.kind === "sim" && ch.interactive) ch.interactive.bind();
  if (s.kind === "tf") bindTf(s);
  // 比較表（table.cmp）は、スマホで行をカードにするとき、各セルに列見出しを出す
  document.querySelectorAll("#view table.cmp").forEach(t => { const hs = [...t.querySelectorAll("thead th")].map(h => h.textContent.trim());
    t.querySelectorAll("tbody tr").forEach(r => [...r.children].forEach((c, k) => { if (c.tagName === "TD" && hs[k]) c.dataset.label = hs[k]; })); });
  bindNav2(i);
}

// ---- ○✕ ----
function tfHTML(s){
  return `<div class="tf">${s.tf.map((r, k) => {
    const a = st.tf[k];
    const okb = a === undefined ? "" : (a === true ? (r.a ? "ok" : "ng") : "");
    const ngb = a === undefined ? "" : (a === false ? (!r.a ? "ok" : "ng") : "");
    return `<div class="tf-row"><p>${esc(r.s)}</p><div class="tf-btns">
      <button data-k="${k}" data-v="1" class="${okb}" aria-label="○" ${a !== undefined ? "disabled" : ""}>○</button>
      <button data-k="${k}" data-v="0" class="${ngb}" aria-label="✕" ${a !== undefined ? "disabled" : ""}>✕</button></div>
      ${a !== undefined ? `<p class="exp">${a === r.a ? "正解。" : "答えは " + (r.a ? "○" : "✕") + "。"}${esc(r.why)}</p>` : ""}</div>`;
  }).join("")}</div>`;
}
function bindTf(s){
  document.querySelectorAll(".tf-btns button").forEach(b => b.onclick = () => {
    st.tf[+b.dataset.k] = b.dataset.v === "1"; save();
    if (s.tf.every((_, k) => st.tf[k] !== undefined)) complete(s.id);
    render();
  });
}

// ---- 章末テスト ----
// CHテスト（parts がない章は章末テスト1つ）。状態はテストのステップごとに st.tests[ステップID] に持つ
const curTest = () => ch.steps[st.cur];
const testQs = () => { const s = curTest(); return s.qs ? s.qs.map(i => ch.test[i]) : ch.test; };
const testName = () => { const s = curTest(); return ch.parts ? `${partLabel(s.part)}のテスト` : "章末テスト"; };
function TS(v){ st.tests = st.tests || {}; const id = curTest().id; if (v !== undefined) st.tests[id] = v; return st.tests[id] || (id === "test" && st.test ? st.test : null); }
function renderTest(){
  clearInterval(timer);
  const t = TS();
  if (!t || t.phase === "intro") return testIntro();
  if (t.phase === "q") return testQ();
  return testResult();
}
function testIntro(){
  const t0 = TS(), prev = t0 && t0.last, T = testQs(), wrong = (t0 && t0.wrong) || [];
  $("#view").innerHTML = `<div class="eyebrow">${testName()}</div><h2>本番と同じ形で、${T.length}問</h2>
   <div class="prose"><p class="lead">4択から1つ。本番は約50問を60分で解くので、1問あたり約72秒です。時間は目安として表示しますが、止まりません。</p>
   <p>終わると、点数と、選んだ選択肢ごとの解説が出ます。間違えた問題は「復習リスト」に入り、あとで解き直せます。</p></div>
   ${prev !== undefined && prev !== null ? `<p class="meta"><span>前回の結果：${prev} / ${T.length} 問</span></p>` : ""}
   <div class="actions"><button class="btn ghost" id="prev">← 前へ</button>
   <div style="display:flex;gap:10px;flex-wrap:wrap">${wrong.length ? `<button class="btn ghost" id="retry">復習リスト（${wrong.length}問）</button>` : ""}<button class="btn warm" id="start">始める</button></div></div>`;
  $("#prev").onclick = () => go(st.cur - 1);
  $("#start").onclick = () => startTest(T.map((_, k) => k));
  if ($("#retry")) $("#retry").onclick = () => startTest(wrong.slice());
}
function startTest(list){ const o = TS() || {}; TS({phase:"q", list, at:0, picks:{}, last:o.last, wrong:o.wrong || []}); save(); renderTest(); }
function testQ(){
  const t = TS(), T = testQs(), qi = t.list[t.at], q = T[qi], a = t.picks[qi], answered = a !== undefined;
  const btns = q.choices.map((c, k) => {
    const cls = answered ? (c.ok ? "ok" : (k === a ? "ng" : "dim")) : "";
    return `<button class="ch ${cls}" data-k="${k}" ${answered ? "disabled" : ""}><span class="k">${KEYS[k]}</span><span>${esc(c.t)}</span></button>`;
  }).join("");
  const right = answered && q.choices[a].ok;
  $("#view").innerHTML = `<div class="test-top"><div class="eyebrow">${testName()}　${t.at + 1} / ${t.list.length}</div>
   <div class="pace" id="pace"><span>目安 72秒</span><span class="ring"><i id="ring"></i></span><span id="sec">72</span></div></div>
   <div class="q" style="margin-top:8px"><div class="q-head">問${t.at + 1} <span class="q-tag">${q.tag}</span></div>
   <p class="q-text">${esc(q.q)}</p><div class="choices">${btns}</div>
   ${answered ? `<div class="fb" role="status"><b class="${right ? "ok" : "ng"}">${right ? "正解" : "不正解"}</b><p class="why">${esc(q.choices[a].why)}</p></div>` : ""}</div>
   <div class="actions"><span></span>${answered ? `<button class="btn ${t.at === t.list.length - 1 ? "warm" : ""}" id="tnext">${t.at === t.list.length - 1 ? "結果を見る" : "次の問題 →"}</button>` : ""}</div>`;
  document.querySelectorAll(".ch").forEach(b => b.onclick = () => { t.picks[qi] = +b.dataset.k; save(); testQ(); });
  if ($("#tnext")) $("#tnext").onclick = () => { if (t.at === t.list.length - 1) t.phase = "done"; else t.at++; save(); renderTest(); };
  if (!answered){
    let left = 72; const ring = $("#ring"), sec = $("#sec"), pace = $("#pace");
    timer = setInterval(() => { left--; sec.textContent = left >= 0 ? left : "+" + (-left); ring.style.width = Math.max(0, left / 72 * 100) + "%"; if (left < 0) pace.classList.add("over"); if (left < -600) clearInterval(timer); }, 1000);
  }
}
function testResult(){
  const t = TS(), T = testQs(), s = curTest();
  const rows = t.list.map(qi => ({qi, q:T[qi], a:t.picks[qi], ok:T[qi].choices[t.picks[qi]] && T[qi].choices[t.picks[qi]].ok}));
  const n = rows.filter(r => r.ok).length;
  const wrong = rows.filter(r => !r.ok).map(r => r.qi);
  const full = t.list.length === T.length;
  t.wrong = Array.from(new Set(full ? wrong : (t.wrong || []).filter(x => !rows.find(r => r.qi === x && r.ok))));
  if (full) t.last = n;
  complete(s.id); save();
  const rate = Math.round(n / t.list.length * 100), unit = ch.parts ? "このCH" : "この章";
  const nextI = st.cur + 1 < ch.steps.length ? st.cur + 1 : -1;
  $("#view").innerHTML = `<div class="eyebrow">${full ? testName() + "の結果" : "復習の結果"}</div><h2>${rate >= 70 ? unit + "は合格ラインです" : "もう一度、本文に戻りましょう"}</h2>
   <div class="score"><div class="big">${n}<small> / ${t.list.length}</small></div>
   <div class="prose"><p style="margin:0">正答率 ${rate}%。検定の合格ラインは公開されていないので、この講座では<b>70%</b>を目安にしています。</p></div></div>
   <ol class="rev">${rows.map(r => `<li><span class="mk ${r.ok ? "ok" : "ng"}">${r.ok ? "○" : "✕"}</span>${esc(r.q.q)}
     <details ${r.ok ? "" : "open"}><summary>解説</summary>
      <p>あなたの答え：${KEYS[r.a]}　${esc(r.q.choices[r.a].t)}<br>${esc(r.q.choices[r.a].why)}</p>
      ${r.ok ? "" : `<p>正解：${KEYS[r.q.choices.findIndex(c => c.ok)]}　${esc(r.q.choices.find(c => c.ok).t)}<br>${esc(r.q.choices.find(c => c.ok).why)}</p>`}
     </details></li>`).join("")}</ol>
   <div class="actions"><button class="btn ghost" id="again">最初から解き直す</button>
   ${t.wrong.length ? `<button class="btn ghost" id="wr">間違えた問題だけ（${t.wrong.length}問）</button>` : ""}
   ${nextI >= 0 ? `<button class="btn warm" id="nextpart">次のCH（${partLabel(ch.steps[nextI].part)}）へ →</button>` : `<a class="btn" href="#home">講座トップへ</a>`}</div>
   ${nextI < 0 ? srcHTML() : ""}`;
  $("#again").onclick = () => startTest(T.map((_, k) => k));
  if ($("#wr")) $("#wr").onclick = () => startTest(t.wrong.slice());
  if ($("#nextpart")) $("#nextpart").onclick = () => go(nextI);
}
function srcHTML(){
  const one = s => typeof s === "string" ? esc(s)
    : `${s.url ? `<a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.t)}</a>` : esc(s.t)}${s.checked ? `（${esc(s.checked)} 確認）` : ""}`;
  const sv = (COURSE.site || {}).supervisor, m = ch.meta || {};
  const sup = sv && m.supervised ? `<br><b>監修</b>　${esc(sv)}（${esc(m.supervised)}）` : "";
  return `<p class="note"><b>出典</b><br>${ch.sources.map((s, k) => `[${k + 1}] ${one(s)}`).join("<br>")}<br>問題の場面はすべて架空です。${sup}</p>`; }

route();
})();
