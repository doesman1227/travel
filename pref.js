// 行ったところを都道府県別に並べる。場所・旅行の index.html と picks.html が読む。
// picks.html では data-lane="picks" を付けて、また行きたいところ（メモか印 again を持つもの）だけにする。
// 共通の app.js は三セクションで同じ文面なので、都道府県別はこちらに分けてある（map.js と同じ考え）。
// 地方ごとに一枚のカードにして、その中に県ごとの行を置く。見た目は領域別のカードと同じ形。
// 県は build_items.py の PREFS に書く。書いていない行ったところは「都道府県不明」にまとめる。
(() => {
  const box = document.querySelector("[data-prefs]");
  if (!box) return;
  const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
  const icon = name => `<svg class="ic" aria-hidden="true"><use href="#ic-${esc(name)}"/></svg>`;
  const link = it => it.url
    ? `<a class="kb" href="${esc(it.url)}" target="_blank" rel="noopener">${esc(it.title)}</a>`
    : esc(it.title);
  const names = list => list.map(it => `<span class="un">${link(it)}</span>`).join("");

  fetch("items.json", {cache: "no-cache"}).then(r => r.json()).then(data => {
    const all = data.items || [];
    const items = box.dataset.lane === "picks" ? all.filter(it => it.memo || it.again) : all;
    const byTitle = (a, b) => a.title.localeCompare(b.title, "ja");
    let shown = 0, prefN = 0;

    const cards = (data.regions || []).map(r => {
      const rows = r.prefs.map(p => {
        const got = items.filter(it => it.pref === p).sort(byTitle);
        if (!got.length) return "";
        prefN++;
        return `<div class="sub"><dt>${esc(p)}</dt><dd>${names(got)}</dd></div>`;
      }).join("");
      if (!rows) return "";
      const n = items.filter(it => r.prefs.includes(it.pref)).length;
      shown += n;
      return `<div class="use">
        <div class="uh">
          <span class="badge">${icon("pin")}</span>
          <span class="ut"><b>${esc(r.name)}</b><span class="uen">${esc(r.en)}</span></span>
          <span class="n">${n}件</span>
        </div>
        <dl class="subs">${rows}</dl>
      </div>`;
    }).join("");

    // 県を書いていないものは、黙って消さずに最後の一枚へ。
    const rest = items.filter(it => !it.pref).sort(byTitle);
    const restCard = rest.length ? `<div class="use">
        <div class="uh">
          <span class="badge">${icon("star")}</span>
          <span class="ut"><b>都道府県不明</b><span class="uen">UNKNOWN</span></span>
          <span class="n">${rest.length}件</span>
        </div>
        <dl class="subs"><div class="sub"><dd>${names(rest)}</dd></div></dl>
      </div>` : "";

    box.innerHTML = cards + restCard || `<p class="empty">まだありません。</p>`;
    const c = document.querySelector("[data-pref-count]");
    if (c) c.textContent = prefN ? `${prefN}都道府県・${shown}件` : "";
  }).catch(() => { box.innerHTML = '<p class="empty">データを読み込めませんでした。</p>'; });
})();
