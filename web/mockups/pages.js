/* Codicil mockups: page renderers. Reads window.DATA through App. */
(function () {
  "use strict";
  const { D, S, esc, nums, obj, icon, chip, typeChip, statusChip, voteText, signalRow, sourceLine, redline, sideBySide, chrome } = window.App;
  const B = D.bill;
  const $ = (sel) => document.querySelector(sel);
  const page = document.body.dataset.page;
  const BILL_SIGNALS = D.signals.filter((s) => s.bill === B.sign);
  const pct = (a, b) => Math.round((100 * a) / Math.max(b, 1));

  /* ---------- shared blocks ---------- */
  const reportSource = (permalink) => sourceLine({ label: `Доклад за второ гласуване, № ${B.report.stan}`, date: B.report.date, url: B.report.url, sha: B.report.sha, permalink });
  const citeText = (label, quote) => `${label}. ${quote} Източник: ${S.report} на ${B.committee} от ${B.report.date}, ${B.report.url}. SHA-256 ${B.report.sha}.`;
  const actions = (cite, extra = "") => `<div class="actions no-print">
      <button type="button" class="btn btn--quiet" data-cite="${esc(cite)}">${icon("copy")}${S.copy}</button>
      <button type="button" class="btn btn--quiet" data-print>${icon("print")}${S.print}</button>${extra}
      <span class="small muted" data-copied role="status"></span></div>`;

  function unit102(single) {
    const u = B.s102, quote = u.committeeText.join(" ");
    const plenaryDate = B.stages[3].date;
    return `<section class="unit${single ? " unit--single" : ""}" id="u102" aria-labelledby="${single ? "h-page" : "h-u102"}">
      ${single ? "" : `<div class="unit-head">
        <h3 id="h-u102">§ 102 (нов)<span class="law">${esc(u.law)}</span></h3>
        <div class="chips">${typeChip("law")}${statusChip("adopted_plenary")}</div>
      </div>`}
      <p class="what">Между първо и второ четене е добавен § 102, който изменя ${esc(obj(u.law))}. Параграфът е нов: във внесения текст няма съответен параграф.</p>
      <div>
        <div class="quote-cap"><b>${S.comText}</b><span class="muted">${S.billText}: няма, параграфът е нов</span></div>
        <blockquote class="quote"><p>${nums(quote)}</p></blockquote>
        ${reportSource(single ? null : "signal.html")}
      </div>
      <div class="tablewrap"><table>
        <caption>Думи и числа, които § 102 заменя</caption>
        <thead><tr><th scope="col">Място в кодекса</th><th scope="col">Думите</th><th scope="col"><span class="vh">посока</span></th><th scope="col">се заменят с</th></tr></thead>
        <tbody><tr><td>чл. 123а, ал. 2, т. 5</td><td>„<span class="num">16 или 24</span>“</td><td class="arrow" aria-hidden="true">→</td><td>„<span class="num">16 или 28</span>“</td></tr></tbody>
      </table></div>
      <dl class="facts">
        <dt>${S.proposedBy}</dt><dd>н.п. ${esc(u.proposal.who)}, ${esc(u.proposal.route)}</dd>
        <dt>${S.decision}</dt><dd>„${esc(u.proposal.decision)}“</dd>
        <dt>${S.statusL}</dt><dd>Прието в пленарна зала на <span class="num">${esc(plenaryDate)}</span>: ${voteText(u.vote, u.block)}. Законът е обнародван в ${esc(B.stages[4].dv)}; текстът на § 102 не е сверен с обнародвания текст.</dd>
        <dt>Цитат от стенограмата</dt><dd>„${esc(u.plenaryQuote)}“ <a href="${esc(B.stenogram.url)}">Стенограма № ${esc(B.stenogram.id)}, ${esc(B.stenogram.date)}</a></dd>
        <dt>${S.document}</dt><dd>Доклад за второ гласуване на ${esc(B.committee)}, <span class="num">${esc(B.report.date)}</span></dd>
      </dl>
      <details><summary>Текстът на предложението, както е в доклада</summary><div class="body"><blockquote class="quote"><p>${u.proposal.text.map(nums).join("</p><p>")}</p></blockquote></div></details>
      ${actions(citeText("§ 102 (нов), " + u.law, "„" + quote + "“"), single ? "" : `<a class="btn btn--quiet" href="signal.html">${icon("link")}Само този сигнал</a>`)}
      ${single ? `<p class="standing">${S.standing}</p>` : ""}
    </section>`;
  }


  /* ---------- side by side, aligned paragraph by paragraph ---------- */
  const norm = (t) => t.replace(/[“”„"]/g, '"').replace(/\s+/g, " ").trim();
  function lcs(a, b, eq) {
    const n = a.length, m = b.length, T = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
    for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) T[i][j] = eq(a[i], b[j]) ? T[i + 1][j + 1] + 1 : Math.max(T[i + 1][j], T[i][j + 1]);
    const out = []; let i = 0, j = 0;
    while (i < n || j < m) {
      if (i < n && j < m && eq(a[i], b[j])) { out.push(["=", a[i], b[j]]); i++; j++; }
      else if (j < m && (i === n || T[i][j + 1] >= T[i + 1][j])) out.push(["+", null, b[j++]]);
      else out.push(["-", a[i++], null]);
    }
    return out;
  }
  function wordPair(l, r) {
    const ops = lcs(l.split(" "), r.split(" "), (x, y) => x === y);
    const side = (keep, tag) => {
      const parts = []; let run = [], mode = null;
      const flush = () => { if (!run.length) return; const t = nums(run.join(" ")); parts.push(mode ? `<${tag}><span class="vh">${tag === "del" ? S.del : S.ins}</span>${t}</${tag}>` : t); run = []; };
      for (const [t, x, y] of ops) {
        if (t === "=") { if (mode) flush(); mode = null; run.push(x); }
        else if (t === keep) { if (!mode) flush(); mode = true; run.push(keep === "-" ? x : y); }
      }
      flush(); return parts.join(" ");
    };
    return [side("-", "del"), side("+", "ins")];
  }
  function aligned(billLines, comLines, uid) {
    const L = (billLines || []).map(norm), Rr = (comLines || []).map(norm);
    const ops = lcs(L, Rr, (x, y) => x === y);
    const rows = []; let k = 0;
    while (k < ops.length) {
      if (ops[k][0] === "=") { const eq = []; while (k < ops.length && ops[k][0] === "=") eq.push(ops[k++][1]); rows.push({ eq }); continue; }
      const dl = [], il = [];
      while (k < ops.length && ops[k][0] !== "=") { if (ops[k][0] === "-") dl.push(ops[k][1]); else il.push(ops[k][2]); k++; }
      for (let i = 0; i < Math.max(dl.length, il.length); i++) rows.push({ l: dl[i] ?? null, r: il[i] ?? null });
    }
    let f = 0;
    const html = rows.map((row) => {
      if (row.eq) {
        const body = row.eq.map((t) => `<div class="al-row al-eq"><div>${nums(t)}</div><div>${nums(t)}</div></div>`).join("");
        if (row.eq.length <= 2) return body;
        const id = `${uid}-eq${f++}`;
        return `<div class="al-fold"><button type="button" class="fold" aria-expanded="false" data-fold="${id}">… ${row.eq.length} реда без промяна</button><div hidden data-folded="${id}">${body}</div></div>`;
      }
      if (row.l != null && row.r != null) { const [a, b] = wordPair(row.l, row.r); return `<div class="al-row al-ch"><div>${a}</div><div>${b}</div></div>`; }
      if (row.l != null) return `<div class="al-row al-ch"><div><del><span class="vh">${S.del}</span>${nums(row.l)}</del></div><div class="al-none">няма в текста на комисията</div></div>`;
      return `<div class="al-row al-ch"><div class="al-none">няма във внесения текст</div><div><ins><span class="vh">${S.ins}</span>${nums(row.r)}</ins></div></div>`;
    }).join("");
    return `<div class="aligned">
      <div class="al-row al-head" aria-hidden="true"><div>${S.billText}</div><div>${S.comText}</div></div>${html}</div>`;
  }

  function unitRewrite(u, id) {
    const p = u.proposals[0];
    return `<section class="unit" id="${id}" aria-labelledby="h-${id}">
      <div class="unit-head">
        <h3 id="h-${id}">${esc(u.label)}<span class="law">Закон за кредитните институции</span></h3>
        <div class="chips">${typeChip("rewrite")}${statusChip("committee")}</div>
      </div>
      <p class="what">Комисията предлага нова редакция на ${esc(u.label)} от внесения текст: <span class="num">${u.changes}</span> промени в думите. Законът е обнародван (${esc(B.stages[4].dv)}); тази редакция не е сверена с обнародвания текст.</p>
      <div>
        <p class="legend"><span><del>зачеркнато</del> = изтрито от внесения текст</span><span><ins>подчертано</ins> = добавено от комисията</span></p>
        ${aligned(u.billText, u.committeeText, id)}
        ${reportSource(null)}
      </div>
      <dl class="facts">
        <dt>${S.proposedBy}</dt><dd>${p ? `н.п. ${esc(p.who)}${p.route ? ", " + esc(p.route) : ""}` : "внесено от комисията"}</dd>
        <dt>${S.decision}</dt><dd>${p && p.decision ? `„${esc(p.decision)}“` : "—"}</dd>
        <dt>${S.statusL}</dt><dd>Подкрепено от комисията. Предложение: не е проверено в стенограмата.</dd>
        <dt>${S.document}</dt><dd>Доклад за второ гласуване на ${esc(B.committee)}, <span class="num">${esc(B.report.date)}</span></dd>
      </dl>
      ${actions(citeText(u.label + ", Закон за кредитните институции", "Нова редакция, предложена от комисията."))}
    </section>`;
  }

  function progress() {
    return `<ol class="progress">${B.stages.map((s) => `<li class="done"><span class="dot" aria-hidden="true"></span>
      <span><span class="st">${esc(s.name)}</span><span class="vh"> (завършен етап)</span><span class="dt">${esc(s.date || s.dv || "")}</span></span></li>`).join("")}</ol>`;
  }


  /* ---------- home: five bands that tell the story, each with its own visual ---------- */
  function homeBands(u) {
    const law = D.signals.filter((x) => x.type === "law");
    return `
    <section class="band band--plain" aria-labelledby="b1">
      <div class="band-in">
        <div class="band-head">
          <h2 id="b1">Как се използва Codicil</h2>
          <p class="muted">Четири стъпки: от закона, който следите, до документа в Народното събрание.</p>
        </div>
        <ol class="howto howto--panel">
          <li><h3>Напиши закона, който те интересува</h3><p>Например „Кодекс на труда“. Стига и част от името.</p></li>
          <li><h3>Виж докъде е стигнала промяната</h3><p>Всеки резултат показва етапите на законопроекта: стигнал е до етапа, още не, или не сме го проверили.</p></li>
          <li><h3>Прочети самия текст</h3><p>Показваме параграфа, който променя закона. Знакът (…) заменя дългия списък с предишни промени на закона.</p></li>
          <li><h3>Провери в оригинала и действай</h3><p>Връзките водят към документа в Народното събрание. Можеш да копираш фактите и източниците и да добавиш своята позиция.</p></li>
        </ol>
      </div>
    </section>

    <section class="band band--tint" aria-labelledby="b2">
      <div class="band-in center">
        <h2 id="b2">Промени, добавени между двете гласувания</h2>
        <p>Промени на други закони, които не са били във внесения законопроект. Приложението ги откри в докладите на комисиите и в стенограмите.</p>
        <p class="example">В Кодекса за социално осигуряване, чл. 123а, ал. 2, т. 5: <del><span class="vh">${S.del}</span>„<span class="num">16 или 24</span>“</del> <ins><span class="vh">${S.ins}</span>„<span class="num">16 или 28</span>“</ins><span class="mono muted">${esc(B.sign)}, § 102</span></p>
        <p><a href="signali.html?type=law">Всички ${law.length} добавени промени</a></p>
      </div>
    </section>

    <section class="band band--plain" aria-labelledby="b3">
      <div class="band-in split ex-split">
        <div class="band-text">
          <h2 id="b3">Три примера, проверени от човек</h2>
          <p>Сверени са с доклада на комисията преди второто гласуване.</p>
          <p><a class="pen-link" href="signali.html">Всички сигнали</a></p>
        </div>
        <div class="panel">
          <p class="panel-head"><span>Проверени примери</span><span class="num">3</span></p>
          <ul class="ex-rows">
            <li><a href="zakonoproekt.html#u102">
              <span class="tag">52-602-01-13</span>
              <span class="ex-t">Кредитни институции</span>
              <span class="ex-w">нов § 102 изменя Кодекса за социално осигуряване</span>
              <span class="chips">${typeChip("law")}</span>
              <span class="ex-go" aria-hidden="true">→</span></a></li>
            <li><a href="signali.html?q=52-602-01-29">
              <span class="tag">52-602-01-29</span>
              <span class="ex-t">Чужденци</span>
              <span class="ex-w">§ 37 и § 38 изменят Закона за здравното осигуряване и Закона за омбудсмана</span>
              <span class="chips">${typeChip("law")}${chip(S.linked, "chip--quiet")}</span>
              <span class="ex-go" aria-hidden="true">→</span></a></li>
            <li><a href="signali.html?q=52-602-01-19">
              <span class="tag">52-602-01-19</span>
              <span class="ex-t">Бюджет 2026</span>
              <span class="ex-w">предложение № 52-654-04-63 променя суми в чл. 16</span>
              <span class="chips">${typeChip("numbers")}</span>
              <span class="ex-go" aria-hidden="true">→</span></a></li>
          </ul>
        </div>
      </div>
    </section>

    <section class="band band--wash" aria-labelledby="b4">
      <div class="band-in">
        <h2 id="b4">Сигналът е покана да прочетете, не оценка</h2>
        <div class="ledger">
          <div><h3>Показваме</h3><ul>
            <li>какво е променено и къде, с цитат</li><li>кой е подписал предложението</li>
            <li>решението на комисията и гласуването, когато е проверено</li><li>връзка към документа и неговия отпечатък</li></ul></div>
          <div><h3>Не твърдим</h3><ul>
            <li>дали промяната е законосъобразна</li><li>какви са намеренията на някого</li>
            <li>че предложение е приет закон</li><li>че обнародван закон вече е в сила</li></ul></div>
        </div>
        <p class="small"><a href="kak-raboti.html">Как работи и колко точно е сравнението</a></p>
      </div>
    </section>

    <section class="band band--ink band--curve" aria-labelledby="b5">
      <div class="band-in center">
        <h2 id="b5">Какво можеш да направиш</h2>
        <p>Организации и граждани могат да изпращат писмени становища до Народното събрание.</p>
        <p class="actions"><a class="btn btn--onink" href="signali.html">Вижте сигналите</a><a class="btn btn--ghost" href="zakoni.html">${icon("rss")}Следете закон</a></p>
      </div>
    </section>`;
  }

  /* ================= pages ================= */
  const R = {};

  R.home = () => {
    const u = B.s102;
    $("#main").innerHTML = `
      <section class="hero3d" aria-labelledby="hero-h">
        <div class="hero3d-text">
          <h1 id="hero-h" class="stairs"><span>Виж кои други закони се <span class="pen-under">променят вътре.</span></span></h1>
          <p class="lead">Заглавието на един законопроект назовава един закон, но вътре може да се променят и други. Codicil ти показва къде се променя законът, който те интересува, докъде е стигнала промяната и къде да я провериш.</p>
          <p class="actions"><a class="btn btn--primary" href="signali.html">Вижте сигналите</a><a class="btn" href="zakoni.html">${icon("rss")}Следете закон</a></p>
          <p class="datadate">${S.dataDate} ${esc(D.dataDate)} · ${D.signals.length} сигнала в макета</p>
        </div>
        <p class="vh">Пример: в ${esc(B.title)} (${esc(B.sign)}) комисията добавя нов § 102, който изменя ${esc(obj(u.law))}: в чл. 123а, ал. 2, т. 5 думите „16 или 24“ се заменят с „16 или 28“. Прието в пленарна зала: ${voteText(u.vote, u.block)}. Източник: доклад № ${esc(B.report.stan)} от ${esc(B.report.date)}.</p>
        <div class="stage" aria-hidden="true" id="stage">
          <div class="stack" id="stack">
            <div class="sheet sheet--back">
              <p class="sh-cap">Внесен текст</p>
              <p class="sh-id mono">${esc(B.sign)} · внесен ${esc(B.stages[0].date)}</p>
              <p class="sh-title">${esc(B.title)}</p>
              <i class="bar w9"></i><i class="bar w7"></i><i class="bar w8"></i><i class="bar w5"></i>
              <div class="gap"><span>§ 102 — няма</span></div>
              <i class="bar w8"></i><i class="bar w9"></i><i class="bar w6"></i><i class="bar w7"></i><i class="bar w4"></i>
            </div>
            <div class="sheet sheet--front">
              <p class="sh-cap">Текст на комисията</p>
              <p class="sh-id mono">доклад № ${esc(B.report.stan)} · ${esc(B.report.date)}</p>
              <i class="bar w9"></i><i class="bar w6"></i>
              <p class="sh-par"><span class="circled">§ 102.<svg viewBox="0 0 100 50" preserveAspectRatio="none"><path d="M8 28C6 12 40 4 70 7s30 18 22 30-58 12-78 2C5 32 6 20 18 14"/></svg></span> В Кодекса за социално осигуряване (обн., ДВ …) в чл. 123а, ал. 2, т. 5 думите <del>„16 или 24“</del> <ins>„16 или 28“</ins>.</p>
              <i class="bar w8"></i><i class="bar w9"></i><i class="bar w5"></i>
              <p class="sh-sha mono">SHA-256 ${esc(B.report.sha.slice(0, 12))}…</p>
            </div>
            <p class="note n1"><b>изменя друг закон</b> ${esc(u.law)}</p>
            <p class="note n3">прието в пленарна зала: за <span class="num">${u.vote.for}</span>, против <span class="num">${u.vote.against}</span></p>
          </div>
        </div>
      </section>
      ${homeBands(u)}`;
  };

  R.signals = () => {
    const laws = [...new Set(D.signals.map((s) => s.law))].sort((a, b) => a.localeCompare(b, "bg"));
    $("#main").innerHTML = `<div class="wrap"><div class="read">
      <div class="page-head">
        <h1>Сигнали за проверка</h1>
        <p class="lead">Промени между първо и второ четене, които човек трябва да прочете. Всеки ред води към цитата и документа.</p>
        <p class="datadate">${S.dataDate} ${esc(D.dataDate)}</p>
      </div>
      <form class="filters" role="search" aria-label="Филтри на сигналите" id="f">
        <div class="field f-search"><label for="q">Търсене</label><span class="hint" id="q-hint">Номер на законопроект (напр. 52-602-01-29) или име на закон</span><input class="input" id="q" name="q" type="search" autocomplete="off" aria-describedby="q-hint"></div>
        <div class="field"><label for="t">Вид сигнал</label><select class="select" id="t" name="type"><option value="">Всички</option>${Object.entries(S.type).map(([k, v]) => `<option value="${k}">${v}</option>`).join("")}</select></div>
        <div class="field"><label for="l">Закон</label><select class="select" id="l" name="law"><option value="">Всички</option>${laws.map((l) => `<option>${esc(l)}</option>`).join("")}</select></div>
        <div class="field"><label for="s">Статус</label><select class="select" id="s" name="status"><option value="">Всички</option><option value="adopted_plenary">прието в пленарна зала</option><option value="proposal">подкрепено от комисията, гласуването не е проверено</option></select></div>
      </form>
      <div class="activebar"><p id="count" aria-live="polite"></p><p>Подредени по дата на доклада, най-новите първо.</p></div>
      <p id="active" class="small" hidden></p>
      <ol class="rows" id="list"></ol>
      <div id="none" hidden></div>
      <nav class="pager" aria-label="Страници"><span class="off">Страница 1 от 1</span><ol><li><span class="cur" aria-current="page">1</span></li></ol><span class="off">Следваща</span></nav>
      <p class="standing">${S.standing}</p>
    </div></div>`;
    const f = $("#f"), params = new URLSearchParams(location.search);
    for (const [k, id] of [["q", "q"], ["type", "t"], ["law", "l"], ["status", "s"]]) if (params.get(k)) $("#" + id).value = params.get(k);
    const label = { type: "вид", law: "закон", status: "статус", q: "търсене" };
    const match = (s, q, t, l, st) => (!q || (s.bill + " " + s.law + " " + s.billTitle).toLowerCase().includes(q))
      && (!t || s.type === t) && (!l || s.law === l) && (!st || (st === "adopted_plenary" ? s.status === st : s.status !== "adopted_plenary"));
    function apply() {
      const v = { q: $("#q").value.trim().toLowerCase(), type: $("#t").value, law: $("#l").value, status: $("#s").value };
      const rows = D.signals.filter((s) => match(s, v.q, v.type, v.law, v.status));
      $("#list").innerHTML = rows.map((s) => signalRow(s)).join("");
      const n = rows.length;
      $("#count").innerHTML = n ? `Намерени са <strong>${n}</strong> ${n === 1 ? "сигнал" : "сигнала"}.` : "Няма намерени сигнали.";
      const act = [["q", v.q && `„${$("#q").value.trim()}“`], ["type", v.type && S.type[v.type]], ["law", v.law], ["status", v.status && $("#s").selectedOptions[0].text]].filter((x) => x[1]);
      $("#active").hidden = !act.length;
      $("#active").innerHTML = act.length ? `Филтри: ${act.map(([k, x]) => `${label[k]} ${esc(x)}`).join("; ")}. <button type="button" class="linkbtn" id="clear">изчисти</button>` : "";
      // which single filter, if removed, brings results back
      const back = act.map(([k, x]) => { const w = { ...v, [k]: "" }; return [k, x, D.signals.filter((s) => match(s, w.q, w.type, w.law, w.status)).length]; }).filter((a) => a[2] > 0);
      $("#none").hidden = n > 0;
      $(".pager").hidden = n === 0;
      $("#none").innerHTML = n ? "" : `<div class="msg"><h3>Няма сигнали с тези филтри</h3>${back.length ? `<p>${back.map(([k, x, c]) => `Без филтъра „${esc(label[k])}: ${esc(x)}“ има ${c} ${c === 1 ? "сигнал" : "сигнала"}.`).join(" ")}</p>` : ""}<p><button type="button" class="linkbtn" id="clear2">Изчистете всички филтри</button> или вижте <a href="zakoni.html">законите със сигнали</a>.</p></div>`;
    }
    f.addEventListener("input", apply);
    f.addEventListener("submit", (e) => { e.preventDefault(); apply(); });
    document.addEventListener("click", (e) => { if (e.target.id === "clear" || e.target.id === "clear2") { f.reset(); apply(); $("#q").focus(); } });
    apply();
  };

  R.bill = () => {
    const c = B.report.counts, n = BILL_SIGNALS.length;
    $("#main").innerHTML = `<div class="wrap"><div class="bill-grid">
      <div>
        <div class="page-head">
          <h1>${esc(B.title)}</h1>
          <p class="idline"><span class="mono">${esc(B.sign)}</span><span>внесен ${esc(B.stages[0].date)}</span><span>водеща: ${esc(B.committee)}</span><span><a href="${esc(B.url)}">Страница на законопроекта в parliament.bg</a></span></p>
          <div class="chips">${statusChip("promulgated")}<span class="small muted">${esc(B.stages[4].dv)}. Обнародван не означава в сила: проверете датата на влизане в сила в закона.</span></div>
        </div>

        <section class="section" aria-labelledby="h-sig">
          <div class="section-head"><h2 id="h-sig">${n} сигнала за проверка</h2><span class="small muted">от доклада от ${esc(B.report.date)}</span></div>
          <ol class="rows">${BILL_SIGNALS.map((s) => signalRow(s, { hideBill: true })).join("")}</ol>
          <p class="summary-counts" aria-label="Обобщение на доклада">
            <span><b>${B.report.units}</b> параграфа в доклада</span><span><b>${c.supported}</b> подкрепени без промяна</span>
            <span><b>${c.rewritten}</b> с нова редакция</span><span><b>${c.new}</b> нов</span><span><b>${B.report.unparsed}</b> не успяхме да сравним</span></p>
        </section>

        <section class="section" aria-labelledby="h-cmp">
          <h2 id="h-cmp">Сравнение: внесен текст и текст на комисията</h2>
          <p class="muted small">Показани са параграфите със сигнал. Останалите с нова редакция са в списъка в края на раздела.</p>
          ${unit102(false)}
          ${unitRewrite(B.s4, "u4")}
          ${unitRewrite(B.s75, "u75")}
          <details><summary>${B.editorial.length} редакционни промени: ${B.editorial.map(esc).join(", ")} („заглавие“ → „наименование“)</summary>
            <div class="body"><p>Промени само в думата, с която законът назовава собственото си заглавие. Не се броят за сигнал.</p></div></details>
          <details><summary>Още ${B.otherRewritten.length} параграфа с нова редакция</summary><div class="body">
            <div class="tablewrap"><table><caption class="vh">Параграфи с нова редакция</caption>
              <thead><tr><th scope="col">Параграф</th><th scope="col" class="n">Промени в думите</th><th scope="col">Предложение, подписано от</th></tr></thead>
              <tbody>${B.otherRewritten.map((r) => `<tr><td>${esc(r.label)}</td><td class="n">${r.changes}</td><td>${r.proposer ? "н.п. " + esc(r.proposer) : "—"}</td></tr>`).join("")}</tbody></table></div>
            <p class="small muted">В макета сравнението е отворено само за § 4 и § 75. <a href="${esc(B.report.url)}">Докладът в parliament.bg</a>.</p></div></details>
        </section>
        <p class="standing">${S.standing}</p>
      </div>

      <aside aria-label="Етапи и източници">
        <section><h2>Етапи</h2>${progress()}<p class="small muted">Показани са само проверени етапи.</p></section>
        <section><h2>Източници</h2><ul class="srclist">
          <li><a href="${esc(B.pdf)}">Внесен законопроект (PDF)</a><span class="mono">${esc(B.stages[0].date)} · SHA-256 ${esc(B.pdfSha.slice(0, 12))}…</span><span class="small muted">сканиран документ без текстов слой</span></li>
          <li><a href="${esc(B.report.url)}">Доклад за второ гласуване</a><span class="mono">${esc(B.report.date)} · № ${esc(B.report.stan)} · SHA-256 ${esc(B.report.sha.slice(0, 12))}…</span></li>
          <li><a href="${esc(B.stenogram.url)}">Стенограма № ${esc(B.stenogram.id)}</a><span class="mono">${esc(B.stenogram.date)} · SHA-256 ${esc(B.stenogram.sha.slice(0, 12))}…</span></li>
          <li><span>${esc(B.stages[4].dv)}</span><span class="small muted">обнародван закон; текстът не е сверен в макета</span></li>
        </ul></section>
        <section class="no-print"><h2>Следете закона</h2><p><a href="zakoni.html?q=${encodeURIComponent("кредитните")}">${icon("rss")} Абонамент за Закона за кредитните институции</a></p></section>
      </aside>
    </div></div>`;
  };

  R.signal = () => {
    $("#main").innerHTML = `<div class="wrap"><div class="read">
      <p class="small no-print"><a href="zakonoproekt.html#u102">${icon("back")} ${esc(B.title)}, ${esc(B.sign)}</a></p>
      <div class="page-head">
        <h1 id="h-page">§ 102 (нов): изменение на ${esc(obj(B.s102.law))}</h1>
        <div class="chips">${typeChip("law")}${statusChip("adopted_plenary")}</div>
      </div>
      ${unit102(true)}
      <p class="small no-print"><a href="${esc(B.report.url)}">${icon("ext")} Оригиналът: доклад № ${esc(B.report.stan)} в parliament.bg</a></p>
    </div></div>`;
  };

  const TR = { а: "a", б: "b", в: "v", г: "g", д: "d", е: "e", ж: "zh", з: "z", и: "i", й: "y", к: "k", л: "l", м: "m", н: "n", о: "o", п: "p", р: "r", с: "s", т: "t", у: "u", ф: "f", х: "h", ц: "ts", ч: "ch", ш: "sh", щ: "sht", ъ: "a", ь: "y", ю: "yu", я: "ya" };
  const slug = (s) => s.toLowerCase().split("").map((c) => TR[c] ?? c).join("").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

  R.laws = () => {
    const by = {};
    D.signals.forEach((s) => { (by[s.law] = by[s.law] || []).push(s); });
    const laws = Object.keys(by).sort((a, b) => a.localeCompare(b, "bg"));
    $("#main").innerHTML = `<div class="wrap"><div class="read">
      <div class="page-head">
        <h1>Следете закон</h1>
        <p class="lead">Изберете закон и вземете адреса на абонамента. Новите сигнали за него ще идват при вас, без регистрация и без имейл.</p>
      </div>
      <details class="no-print"><summary>Какво е RSS и как се използва</summary><div class="body">
        <p>RSS е отворен формат за абонамент. Копирайте адреса на закона и го добавете в програма за четене на новини: например Thunderbird, Outlook или приложение за RSS на телефона. Програмата сама проверява за нови сигнали. Не събираме данни за абонатите.</p></div></details>
      <form class="lawsearch" role="search" aria-label="Търсене на закон" id="lf">
        <div class="field"><label for="lq">Име на закон</label><input class="input" id="lq" type="search" autocomplete="off"></div>
      </form>
      <p class="small muted" id="lcount" aria-live="polite"></p>
      <ol class="rows" id="laws"></ol>
      <div id="lnone" hidden></div>
    </div></div>`;
    const draw = () => {
      const q = $("#lq").value.trim().toLowerCase();
      const ls = laws.filter((l) => !q || l.toLowerCase().includes(q));
      $("#laws").innerHTML = ls.map((l) => {
        const n = by[l].length, url = `/api/feed/${slug(l)}.xml`;
        return `<li class="row law-row"><h3 class="row-title">${esc(l)}</h3>
          <a href="signali.html?law=${encodeURIComponent(l)}">${n} ${n === 1 ? "сигнал" : "сигнала"}</a>
          <div class="feed">${icon("rss")}<code>${esc(url)}</code><button type="button" class="btn btn--quiet" data-cite="${esc(url)}">${icon("copy")}Копирай адреса</button><span class="small muted" data-copied role="status"></span></div></li>`;
      }).join("");
      $("#lcount").textContent = `${ls.length} ${ls.length === 1 ? "закон" : "закона"} със сигнали.`;
      $("#lnone").hidden = ls.length > 0;
      $("#lnone").innerHTML = ls.length ? "" : `<div class="msg"><h3>Няма закон с „${esc($("#lq").value.trim())}“ в името</h3><p>Опитайте с една дума от името, например „осигуряване“. Тук са само законите, по които има сигнали.</p></div>`;
    };
    const p = new URLSearchParams(location.search).get("q"); if (p) $("#lq").value = p;
    $("#lf").addEventListener("input", draw); $("#lf").addEventListener("submit", (e) => e.preventDefault());
    draw();
  };

  R.how = () => {
    const e6 = D.eval["2026"], e5 = D.eval["2025"];
    $("#main").innerHTML = `<div class="wrap"><div class="read prose">
      <div class="page-head"><h1>Как работи и какво не твърдим</h1>
        <p class="lead">Какво е сигнал, откъде са данните, колко точно е сравнението и какво още не е проверено.</p></div>
      <ol class="toc">
        <li><a href="#signal">Какво е сигнал</a></li><li><a href="#danni">Откъде са данните</a></li><li><a href="#sravnenie">Как сравняваме</a></li>
        <li><a href="#ai">Какво прави AI и какво не</a></li><li><a href="#tochnost">Измерена точност</a></li><li><a href="#ne">Какво не покриваме</a></li>
        <li><a href="#dumi">Думите, които използваме</a></li><li><a href="#dostapnost">Достъпност</a></li><li><a href="#greshka">Лиценз и грешки</a></li></ol>

      <h2 id="signal">Какво е сигнал</h2>
      <p>Сигналът е автоматична бележка, че между първо и второ четене текстът се е променил по начин, който човек трябва да прочете. Не е оценка на законосъобразността, нито на намеренията на някого.</p>
      <ul><li><b>Изменя друг закон</b>: параграф от текста на комисията изменя закон, различен от основния.</li>
        <li><b>Числа и дати</b>: суми, проценти, срокове или дати са различни от внесения текст.</li>
        <li><b>Преработен текст</b>: комисията предлага нова редакция на параграф.</li></ul>
      <p>Когато добавеният закон е тематично свързан със законопроекта, го казваме изрично.</p>

      <h2 id="danni">Откъде са данните</h2>
      <p>Само от публични документи на Народното събрание: законопроекти, доклади на комисиите за второ гласуване, стенограми, Държавен вестник. Сваляме ги с публични заявки, по една в секунда, и пазим копие. Сайтът не се свързва с parliament.bg, докато го разглеждате. ${S.dataDate} ${esc(D.dataDate)}.</p>
      <p>За окончателното сравнение основен източник е докладът на комисията: той повтаря текста на вносителя параграф по параграф, след това решението на комисията, текста на комисията и всяко предложение на народен представител.</p>

      <h2 id="sravnenie">Как сравняваме</h2>
      <p>Разделяме доклада на параграфи и членове, намираме реда с решението на комисията и сравняваме внесения текст с текста на комисията: първо по параграфи, после по думи. Каквото не успеем да подредим, показваме като връзка към оригинала и го броим. Не гадаем.</p>

      <h2 id="ai">Какво прави AI и какво не</h2>
      <p>В макета няма AI текст. Когато бъде добавено, AI ще пише едно-две изречения за преработен параграф, винаги под цитата и сравнението, с етикет „AI резюме — провери в оригинала“. Всяко число, дата и име на закон в резюмето трябва да се среща в документа, иначе резюмето се отхвърля. Сканираните документи ще се четат автоматично и ще носят етикет „прочетено автоматично от сканиран документ — провери в оригинала“. AI не създава факти и не решава кое е сигнал.</p>

      <h2 id="tochnost">Измерена точност</h2>
      <p>Правилата са написани върху докладите от 2026 г.; докладите от 2025 г. са проверка, която правилата не са виждали. След първата проверка е направена една поправка, затова проверката от 2025 г. не е напълно независима.</p>
      <div class="measure">
        <div><span class="big">${pct(e6.consistent, e6.rewritten)}%</span><span>структурно съгласувани преработени параграфи, 2026 г.</span><span class="mono">${e6.consistent} от ${e6.rewritten} · ${e6.reports} доклада</span></div>
        <div><span class="big">${pct(e5.consistent, e5.rewritten)}%</span><span>същото, доклади от 2025 г.</span><span class="mono">${e5.consistent} от ${e5.rewritten} · ${e5.reports} доклада</span></div>
        <div><span class="big">30 от 30</span><span>верни сигнала „изменя друг закон“ при ръчна проверка на случайна извадка</span></div>
      </div>
      <h3>Още не е измерено</h3>
      <ul><li>Ръчна проверка на 30 случайни параграфа от сравнението.</li><li>Точност на автоматичното четене на сканирани документи.</li>
        <li>Числа с разделител за хилядите: известна грешка, „10 346,7“ се разделя на две.</li></ul>

      <h2 id="ne">Какво не покриваме</h2>
      <ul><li>Законопроекти отпреди 52-рото Народно събрание.</li><li>Обществени поръчки и договори.</li>
        <li>Дали приетият текст е влязъл в сила: „прието в пленарна зала“ не е „в сила“.</li></ul>

      <h2 id="dumi">Думите, които използваме</h2>
      <p>Казваме „сигнал за проверка“, „изменя друг закон“, „предложение, подписано от“, „подкрепено от комисията“. Не даваме оценки. Предложение не наричаме приет текст; „прието“ пишем само след проверка в стенограмата или в Държавен вестник.</p>

      <h2 id="dostapnost">Достъпност</h2>
      <p>Целта е WCAG 2.1, ниво AA: работа само с клавиатура, екранен четец, увеличение до 200%, ширина 320 пиксела, висок контраст и печат. Промените в текста се различават и без цвят: изтритото е зачеркнато, добавеното е подчертано.</p>
      <p>Проверено в макета: светла и тъмна тема, ширина 375 пиксела. Още не е проверено: екранен четец, автоматичен тест за достъпност, режим с принудителни цветове, шрифтове в Windows.</p>

      <h2 id="greshka">Лиценз и грешки</h2>
      <p>Отворен код с лиценз MIT. Ако откриете грешка, посочете номера на законопроекта и параграфа в хранилището на проекта.</p>
    </div></div>`;
  };

  R.states = () => {
    const sec = (id, title, body) => `<section class="section" aria-labelledby="${id}"><h2 id="${id}">${title}</h2><div class="stack">${body}</div></section>`;
    $("#main").innerHTML = `<div class="wrap"><div class="read">
      <div class="page-head"><h1>Състояния и общи елементи</h1>
        <p class="lead">Какво вижда човек, когато няма данни, когато сравнението е непълно и когато текстът е прочетен автоматично. Използва се само в макета.</p></div>

      ${sec("st-status", "Статуси", `<p class="small muted">Прекъсната рамка: предложение. Плътна рамка: проверено в стенограмата или в Държавен вестник.</p>
        <div class="chips">${chip("внесено", "chip--proposal", "dash")}${chip("подкрепено от комисията", "chip--proposal", "dash")}${chip("прието в пленарна зала", "chip--checked", "check")}${chip("обнародвано", "chip--checked", "check")}${chip("оттеглено", "chip--quiet")}</div>
        <div class="chips">${typeChip("law")}${typeChip("numbers")}${typeChip("rewrite")}${chip(S.linked, "chip--quiet")}</div>`)}

      ${sec("st-prog", "Етапи на законопроект", `<ol class="progress">
        <li class="done"><span class="dot" aria-hidden="true"></span><span><span class="st">Внесен</span><span class="vh"> (завършен етап)</span></span></li>
        <li class="cur"><span class="dot" aria-hidden="true"></span><span><span class="st">Доклад за второ гласуване</span><span class="vh"> (текущ етап)</span></span></li>
        <li class="todo"><span class="dot" aria-hidden="true"></span><span><span class="st">Второ гласуване</span><span class="vh"> (предстои)</span></span></li></ol>
        <p class="small muted">Запълнен кръг: завършен. Кръг с точка: текущ. Прекъснат кръг: предстои.</p>`)}

      ${sec("st-num", "Числа: закръгляне, което не е сигнал", `<p>Пример от данните: § 24 от ${esc(D.billsMain["52-602-01-29"].title.replace(/^Законопроект/, "законопроекта"))}, <span class="mono">52-602-01-29</span>. Предложение на н.п. Красимир Иванов по реда на чл. 79, ал. 8, т. 2 от ПОДНС. Разликата е под 1 евро за всяка сума, затова е свита в редакционните промени.</p>
        <details><summary>3 редакционни промени: закръгляне на глоби</summary><div class="body"><div class="tablewrap"><table>
          <caption>Суми в § 24, внесен текст → предложение</caption>
          <thead><tr><th scope="col">Алинея</th><th scope="col">Внесен текст</th><th scope="col"><span class="vh">посока</span></th><th scope="col">Предложение</th></tr></thead>
          <tbody><tr><td>ал. 1</td><td>от <span class="num">51,13 евро</span> до <span class="num">511,29 евро</span></td><td class="arrow" aria-hidden="true">→</td><td>от <span class="num">51 евро</span> до <span class="num">511 евро</span></td></tr>
          <tr><td>ал. 2</td><td>от <span class="num">255,65 евро</span> до <span class="num">2556,46 евро</span></td><td class="arrow" aria-hidden="true">→</td><td>от <span class="num">256 евро</span> до <span class="num">2556 евро</span></td></tr>
          <tr><td>ал. 3</td><td>от <span class="num">511,29 евро</span> до <span class="num">5112,92 евро</span></td><td class="arrow" aria-hidden="true">→</td><td>от <span class="num">511 евро</span> до <span class="num">5113 евро</span></td></tr></tbody></table></div></div></details>`)}

      ${sec("st-labels", "Автоматично създаден текст", `<details><summary>AI резюме — провери в оригинала</summary><div class="body"><p class="muted">В макета няма резюме: функцията още не е изградена. Тук ще стоят едно-две изречения, винаги под цитата и сравнението.</p></div></details>
        <div class="msg msg--dashed"><p class="label-line">${chip("OCR", "chip--quiet")}<span>прочетено автоматично от сканиран документ — провери в оригинала</span></p>
          <p class="small"><a href="${esc(B.pdf)}">Оригиналът: внесен законопроект ${esc(B.sign)} (PDF)</a></p></div>`)}

      ${sec("st-partial", "Непълно сравнение", `<div class="msg"><h3>Не успяхме да сравним 3 параграфа</h3><p>Показваме ги като връзки към доклада, без догадки за съдържанието им.</p>
          <p class="small">Пример за разположение. Броят идва от разчитането на доклада.</p></div>
        <div class="msg msg--dashed"><h3>Не успяхме да сравним този параграф</h3><p>Вижте оригинала: <a href="${esc(B.report.url)}">доклад за второ гласуване № ${esc(B.report.stan)}</a>.</p></div>`)}

      ${sec("st-bill", "Законопроект без доклад", `<div class="msg"><h3>Още няма доклад за второ гласуване</h3><p>Сравнението се появява, когато водещата комисия публикува доклада си. Дотогава виждате внесения текст и етапите.</p></div>
        <div class="msg"><h3>Докладът е проект</h3><p>Комисията още не е гласувала. На мястото на решенията стои „подкрепя / не подкрепя“, затова не показваме решения. Сигналите тук са предварителни.</p></div>`)}

      ${sec("st-empty", "Празни резултати и грешки", `<div class="msg"><h3>Няма сигнали с тези филтри</h3><p>Последният филтър, който премахна всички редове: вид „числа и дати“. <a href="signali.html">Изчистете филтрите</a>.</p></div>
        <div class="msg"><h3>Няма сигнали за този закон</h3><p>Абонаментът за закона работи: новите сигнали ще се появят в него.</p></div>
        <div class="msg"><h3>Данните временно не са достъпни</h3><p>Документите са на <a href="https://www.parliament.bg/bg/bills">parliament.bg</a>. Опитайте отново по-късно.</p></div>`)}
      <p class="standing">${S.standing}</p>
    </div></div>`;
  };

  R.notfound = () => {
    $("#main").innerHTML = `<div class="wrap"><div class="read page-head">
      <h1>Няма такава страница</h1>
      <p class="lead">Адресът може да е сгрешен или законопроектът да няма доклад за второ гласуване.</p>
      <p class="actions"><a class="btn btn--primary" href="signali.html">Към сигналите</a><a class="btn" href="index.html">Начална страница</a></p>
    </div></div>`;
  };

  const NAV = { home: "", signals: "signali.html", bill: "", signal: "", laws: "zakoni.html", how: "kak-raboti.html", states: "", notfound: "" };
  R[page]();
  chrome(NAV[page]);
})();
