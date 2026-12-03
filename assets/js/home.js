/* Home-only interactions. Runs after site.js (which provides window.EO). */
document.addEventListener("DOMContentLoaded", () => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const EO = window.EO || { reduced: false, wantHD: () => false, scrollHandlers: {} };
  const reduced = EO.reduced;
  const pad = (n) => String(Math.floor(n)).padStart(2, "0");
  const fmt = (t) => `${pad(t / 60)}:${pad(t % 60)}.${pad((t % 1) * 100)}`;

  /* what we measure: a card opens that ability's film segment (its text is burned into the picture) in a dialog, sound
     on (the click is the gesture). Nothing downloads before the click; closing (button, Esc, click outside) stops it
     and drops the source. */
  const mv = $("[data-mv]");
  if (mv) {
    const vid = $("[data-mv-video]", mv), ttl = $("[data-mv-title]", mv), sk = $("[data-mv-skills]", mv);
    let opener = null;
    const stop = () => { vid.pause(); vid.removeAttribute("src"); vid.removeAttribute("poster"); vid.load(); };
    const open = (b) => {
      opener = b; stop();
      ttl.textContent = b.dataset.title || ""; sk.textContent = b.dataset.skills || "";
      if (b.dataset.poster) vid.poster = b.dataset.poster;
      // the 1080p cut on a wide window with a fast measured link (the same gate as the other clips), else 720p
      const hd = b.dataset.mplayHd, fast = (window.EO_BW || 0) >= 10 && innerWidth >= 1100;
      vid.src = hd && (window.EO_MAXQ || fast) ? hd : b.dataset.mplay; vid.muted = false;
      if (vid.src.indexOf(hd) >= 0) vid.addEventListener("error", () => { if (opener === b) { vid.src = b.dataset.mplay; vid.play().catch(() => {}); } }, { once: true });   // decode-error fallback only
      if (mv.showModal) mv.showModal(); else mv.setAttribute("open", "");
      vid.play().catch(() => {});
    };
    $$("[data-mplay]").forEach((b) => b.addEventListener("click", () => open(b)));
    $("[data-mv-close]", mv).addEventListener("click", () => mv.close());
    mv.addEventListener("click", (e) => { if (e.target === mv) mv.close(); });
    mv.addEventListener("close", () => { stop(); if (opener) opener.focus(); });
  }

  /* wordmark: CSS sizes it to the column (story.css). This only fine-tunes, after the fonts are ready, when the text is
     off by more than 2 % (e.g. a scrollbar or an older browser without container units); never before first paint. */
  const fit = () => $$("[data-fit]").forEach((el) => {
    const inner = $(".fit-inner", el);
    el.style.fontSize = "";
    const cur = parseFloat(getComputedStyle(el).fontSize), w = inner.getBoundingClientRect().width;
    if (!w || !cur) return;
    const want = Math.min(cur * el.clientWidth / w, 280);
    if (Math.abs(want - cur) / cur > 0.02) el.style.fontSize = want + "px";
  });
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(fit);
  let rz = 0;
  addEventListener("resize", () => { cancelAnimationFrame(rz); rz = requestAnimationFrame(fit); });

  /* hero: channel switcher + telemetry clock */
  const hero = $("[data-hero2]");
  if (hero) {
    const clips = JSON.parse($("[data-hero2-clips]").textContent);
    const vids = $$(".h2o-v", hero), chs = $$(".ch", hero);
    const tName = $("[data-t-name]"), tClock = $("[data-t-clock]"), watch = $("[data-hero-watch]", hero);
    const SLOT = 7;
    let i = 0, cur = 0, timer = null, pinned = false, hoverT = null;
    const src = (c) => (EO.wantHD() && c.hd ? c.hd : c.web);
    const mark = () => chs.forEach((b, k) => { b.classList.remove("is-on"); void b.offsetWidth; b.classList.toggle("is-on", k === i); b.setAttribute("aria-pressed", k === i); });
    const plan = () => { clearTimeout(timer); if (!pinned && !reduced) timer = setTimeout(() => show(i + 1), SLOT * 1000); };
    const show = (n) => {
      i = (n + clips.length) % clips.length;
      const c = clips[i], next = vids[1 - cur];
      next.poster = c.poster; next.src = src(c); next.loop = true;
      const swap = () => { vids[cur].classList.remove("is-on"); next.classList.add("is-on"); vids[cur].pause(); cur = 1 - cur; };
      next.play().then(swap, swap);
      tName.textContent = c.name.toUpperCase();
      watch.href = watch.href.replace(/#.*$/, "") + "#clip=" + c.id;
      mark(); plan();
    };
    chs.forEach((b, k) => {
      b.style.setProperty("--dur", SLOT + "s");
      b.addEventListener("mouseenter", () => { clearTimeout(hoverT); hoverT = setTimeout(() => k !== i && show(k), 260); });
      b.addEventListener("mouseleave", () => clearTimeout(hoverT));
      // a click pins the channel: auto-advance stops, the visitor is in control
      b.addEventListener("click", () => { clearTimeout(hoverT); pinned = true; hero.classList.add("is-pinned"); if (k !== i) show(k); else plan(); });
    });
    vids[0].loop = true;
    // load transition (SITECL 12-03): the poster is the clip's first frame; playback starts only when enough is buffered to
    // run without a stall (canplaythrough, or 2.5 s after canplay on a slow link), so the still turns into motion in place
    if (!reduced) {
      const v0 = vids[0]; let go = false;
      const start = () => { if (go) return; go = true; v0.play().catch(() => {}); };
      v0.addEventListener("canplaythrough", start, { once: true });
      v0.addEventListener("canplay", () => setTimeout(start, 2500), { once: true });
      v0.src = src(clips[0]); v0.load();
    }
    mark(); plan();
    const tick = () => { tClock.textContent = "T+" + fmt(vids[cur].currentTime || 0); requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) { clearTimeout(timer); vids[cur].pause(); }
      else if (!reduced) { vids[cur].play().catch(() => {}); plan(); }
    });
  }

  /* chapter rail: built from the chapter headings; highlights the chapter in view */
  const rail = $("[data-crail]"), chaps = $$(".chap");
  if (rail && chaps.length) {
    chaps.forEach((c, k) => {
      c.id = c.id || "ch" + (k + 1);
      const h = $(".ch-head h2", c), a = document.createElement("a");
      a.href = "#" + c.id;
      a.innerHTML = `<i></i>${String(k + 1).padStart(2, "0")}<span></span>`;
      a.querySelector("span").textContent = h ? h.textContent.replace(/\s+/g, " ").trim() : "";
      rail.appendChild(a);
    });
    const links = $$("a", rail);
    const sync = () => {
      const mid = innerHeight * 0.45;
      let cur = -1;
      chaps.forEach((c, k) => { const r = c.getBoundingClientRect(); if (r.top < mid && r.bottom > mid) cur = k; });
      const first = chaps[0].getBoundingClientRect(), last = chaps[chaps.length - 1].getBoundingClientRect();
      rail.classList.toggle("on", first.top < mid && last.bottom > mid);
      links.forEach((l, k) => l.classList.toggle("on", k === cur));
    };
    addEventListener("scroll", sync, { passive: true }); addEventListener("resize", sync); sync();
  }

  /* the question: one phrase per screen */
  const qcs = $$(".qc"), qticks = $$(".qx-ticks i");
  if (qcs.length && EO.scrollHandlers) {
    EO.scrollHandlers.chunks = (s, p) => {
      const k = Math.min(qcs.length - 1, Math.floor(p * qcs.length));
      qcs.forEach((c, j) => { c.classList.toggle("on", reduced || j === k); c.classList.toggle("past", !reduced && j < k); });
      qticks.forEach((t, j) => t.classList.toggle("on", j <= k));
    };
    EO.onScroll && EO.onScroll();
  }

  /* terminal: lines type in when the section comes into view, then "deployed" */
  $$("[data-type]").forEach((pre) => {
    const host = pre.closest("[data-inview]") || pre;
    const run = () => {
      const lines = $$(".cl", pre), status = (pre.closest("figure") || pre.parentElement).querySelector(".term-status");
      if (reduced) { lines.forEach((l) => l.classList.add("on")); status.classList.add("on"); return; }
      // a real typewriter: one character at a time, with a little human jitter and a pause at line ends
      lines.forEach((l) => $(".cl-t", l).style.setProperty("--chars", "0ch"));
      let k = 0;
      const line = () => {
        if (k > 0) lines[k - 1].classList.remove("typing");
        if (k === lines.length) { lines[k - 1].classList.add("last"); setTimeout(() => status.classList.add("on"), 300); return; }
        const l = lines[k++], txt = $(".cl-t", l), total = txt.textContent.length;
        l.classList.add("on", "typing");
        let n = 0;
        // leading indentation appears at once, like an editor's auto-indent
        while (n < total && txt.textContent[n] === " ") n++;
        const key = () => {
          txt.style.setProperty("--chars", n + "ch");
          if (n >= total) { txt.style.removeProperty("--chars"); setTimeout(line, 220); return; }
          n++;
          const ch = txt.textContent[n - 1];
          setTimeout(key, (ch === "(" || ch === "," ? 70 : 26) + Math.random() * 34);
        };
        key();
      };
      line();
    };
    host.classList.contains("is-in") ? run() : host.addEventListener("eo:inview", run, { once: true });
  });

});


/* how medals are won (home): a format tab shows its flow */
document.addEventListener("DOMContentLoaded", () => {
  const root = document.querySelector("[data-mf]"); if (!root) return;
  const tabs = [...root.querySelectorAll("[data-mf-tab]")], pans = [...root.querySelectorAll("[data-mf-pan]")];
  tabs.forEach((b) => b.addEventListener("click", () => {
    tabs.forEach((x) => { x.classList.toggle("is-on", x === b); x.setAttribute("aria-pressed", x === b); });
    pans.forEach((p) => { p.hidden = p.dataset.mfPan !== b.dataset.mfTab; });
  }));
});

/* section nav: appears once the reader passes the intro; shows the four chapters, the current one highlighted */
document.addEventListener("DOMContentLoaded", () => {
  const bar = document.querySelector("[data-snav-bar]");
  const secs = [...document.querySelectorAll("[data-snav]")];
  if (!bar || !secs.length) return;
  secs.forEach((s) => {
    const a = document.createElement("a");
    a.href = "#" + s.id; a.setAttribute("aria-label", s.dataset.snav);
    a.innerHTML = '<i class="snav-t" aria-hidden="true"></i><span></span>';
    a.querySelector("span").textContent = s.dataset.snav;
    bar.appendChild(a);
  });
  const links = [...bar.querySelectorAll("a")];
  const sync = () => {
    const mid = innerHeight * 0.4;
    bar.classList.toggle("on", secs[0].getBoundingClientRect().top < mid);
    let cur = 0;
    secs.forEach((s, k) => { if (s.getBoundingClientRect().top < mid) cur = k; });
    links.forEach((l, k) => l.classList.toggle("is-on", k === cur));
  };
  addEventListener("scroll", sync, { passive: true }); addEventListener("resize", sync); sync();
});

/* in-text links to One season: remember where the reader was, offer a quiet "back" there */
document.addEventListener("DOMContentLoaded", () => {
  const back = document.querySelector("[data-jl-back]");
  let from = null;
  document.querySelectorAll("[data-jl]").forEach((a) => a.addEventListener("click", () => { from = scrollY; if (back) back.hidden = false; }));
  if (back) back.addEventListener("click", (e) => { e.preventDefault(); if (from != null) window.scrollTo({ top: from, behavior: "smooth" }); back.hidden = true; from = null; });
});

/* sports row: real match loops. A card's clip loads and plays only while the card is on screen (posters otherwise, and
   always with reduced motion or Save-Data); the arrows and the format chips scroll the row. */
document.addEventListener("DOMContentLoaded", () => {
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const saver = !window.EO_MAXQ && !!(navigator.connection && navigator.connection.saveData);
  const still = reduced || saver;
  const vio = new IntersectionObserver((es) => es.forEach((e) => {
    const v = e.target;
    if (e.isIntersecting && !still) {
      if (!v.src) v.src = v.dataset.loop;
      v.play().then(() => v.closest("[data-sr],.pl-fig")?.classList.add("has-play"), () => {});
    } else if (!v.paused) v.pause();
  }), { threshold: 0.35 });
  document.querySelectorAll("video[data-loop]").forEach((v) => { if (still) v.removeAttribute("autoplay"); vio.observe(v); });

  document.querySelectorAll("[data-sr]").forEach((root) => {
    const track = root.querySelector("[data-sr-track]");
    const cards = [...track.querySelectorAll(".spr-card")];
    const step = () => (cards[1] ? cards[1].offsetLeft - cards[0].offsetLeft : track.clientWidth * 0.8);
    const sync = () => {
      const max = track.scrollWidth - track.clientWidth - 2;
      root.querySelector('[data-sr-step="-1"]').disabled = track.scrollLeft < 2;
      root.querySelector('[data-sr-step="1"]').disabled = track.scrollLeft > max;
      // the chip of the format whose first card is nearest the left edge
      let cur = null;
      root.querySelectorAll("[data-sr-fmt]").forEach((c) => { if (c.offsetLeft - track.offsetLeft <= track.scrollLeft + step() / 2) cur = c.dataset.srFmt; });
      root.querySelectorAll("[data-sr-go]").forEach((b) => b.classList.toggle("is-on", b.dataset.srGo === (cur || "duel")));
    };
    root.querySelectorAll("[data-sr-step]").forEach((b) => b.addEventListener("click", () => {
      const n = Math.max(1, Math.floor(track.clientWidth / step()) - 1);
      track.scrollBy({ left: +b.dataset.srStep * n * step(), behavior: reduced ? "auto" : "smooth" });
    }));
    root.querySelectorAll("[data-sr-go]").forEach((b) => b.addEventListener("click", () => {
      const c = root.querySelector(`[data-sr-fmt="${b.dataset.srGo}"]`);
      if (c) track.scrollTo({ left: c.offsetLeft - track.offsetLeft - parseFloat(getComputedStyle(track).paddingLeft || 0), behavior: reduced ? "auto" : "smooth" });
    }));
    track.addEventListener("scroll", () => requestAnimationFrame(sync), { passive: true });
    addEventListener("resize", sync); sync();
  });

  /* architecture: the arena clip sits under the figure's transparent arena box (kept in place on resize) */
  document.querySelectorAll("[data-arena-vid]").forEach((v) => {
    const host = v.parentElement, box = host.querySelector(".pl-arena > rect"), fig = host.closest(".pl-fig");
    if (!box) return;
    const place = () => {
      const a = box.getBoundingClientRect(), h = host.getBoundingClientRect();
      Object.assign(v.style, { left: a.left - h.left + host.scrollLeft + "px", top: a.top - h.top + "px", width: a.width + "px", height: a.height + "px" });
    };
    place(); addEventListener("resize", place); new ResizeObserver(place).observe(host);
    v.addEventListener("playing", () => fig.classList.add("has-play"), { once: true });
  });

  /* leaderboard sections: Medals | Win rate | Head-to-head (without JS all three panels show one after another) */
  /* the home blocks lost their Win rate tab (Chi 11-26): an old link to it opens the Leaderboard page's Win rate view */
  { const m = location.hash.match(/^#lb[pt]-(episodic|continuous)-win$/);
    if (m) location.replace(location.pathname.replace(/index\.html$/, "") + "leaderboard/#" + (m[1] === "episodic" ? "arena" : "medals") + "-win"); }
  document.querySelectorAll("[data-lbx]").forEach((root) => {
    root.classList.add("is-js");
    const tabs = [...root.querySelectorAll("[data-lbx-tab]")];
    const pick = (k) => {
      tabs.forEach((t) => { const on = t.dataset.lbxTab === k; t.classList.toggle("is-on", on); t.setAttribute("aria-selected", on); t.tabIndex = on ? 0 : -1; });
      root.querySelectorAll("[data-lbx-p]").forEach((p) => p.classList.toggle("is-on", p.dataset.lbxP === k));
    };
    tabs.forEach((t, i) => {
      t.addEventListener("click", () => pick(t.dataset.lbxTab));
      t.addEventListener("keydown", (e) => {
        const d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0; if (!d) return;
        const n = tabs[(i + d + tabs.length) % tabs.length]; pick(n.dataset.lbxTab); n.focus();
      });
    });
  });

  /* head to head: redraw the matrix for a mode and a sport; a tooltip on hover or focus */
  document.querySelectorAll("[data-hh-root]").forEach((root) => {
    const D = JSON.parse(root.querySelector("[data-hh-data]").textContent);
    const tip = root.querySelector("[data-hh-tip]"), sel = root.querySelector("[data-hh-sport]");
    let sport = -1, C = [];
    const fmt = (w, d, l) => (d ? `${w}–${d}–${l}` : `${w}–${l}`);
    const count = () => {
      const n = D.names.length;
      C = Array.from({ length: n }, () => Array.from({ length: n }, () => [0, 0, 0, 0]));
      D.m.forEach(([si, md, a, b, w, lv]) => {
        if (sport !== -1 && si !== sport) return;
        [[a, b], [b, a]].forEach(([x, y]) => { const r = C[x][y]; r[w === x ? 0 : w === -1 ? 1 : 2]++; r[3] += lv; });
      });
    };
    const draw = () => {
      count();
      root.querySelectorAll("td[data-hh]").forEach((td) => {
        const [i, j] = td.dataset.hh.split(",").map(Number), [w, d, l] = C[i][j], n = w + d + l;
        td.classList.toggle("hh-c--0", !n);
        td.tabIndex = n ? 0 : -1;
        if (!n) { td.style.removeProperty("--v"); td.innerHTML = '<span class="hh-p">·</span>'; return; }
        const p = 100 * w / n;
        td.style.setProperty("--v", ((p - 50) / 50).toFixed(3));
        td.innerHTML = `<span class="hh-p">${Math.round(p)}%</span><span class="hh-wl">${fmt(w, d, l)} (${n})</span>`;
      });
      root.querySelectorAll("td[data-hh-t]").forEach((td) => {
        const i = +td.dataset.hhT; let w = 0, d = 0, l = 0;
        C[i].forEach((r, j) => { if (j !== i) { w += r[0]; d += r[1]; l += r[2]; } });
        const n = w + d + l;
        td.innerHTML = n ? `<span class="hh-p">${Math.round(100 * w / n)}%</span><span class="hh-wl">${fmt(w, d, l)} (${n})</span>` : "·";
      });
    };
    sel.addEventListener("change", () => { sport = +sel.value; draw(); hide(); });
    const hide = () => { tip.hidden = true; };
    const show = (td) => {
      const [i, j] = td.dataset.hh.split(",").map(Number), [w, d, l, lv] = C[i][j], n = w + d + l;
      if (!n) { hide(); return; }
      const scope = `${D.mode} · ${sport === -1 ? "all " + D.sports.length + " sports" : D.sports[sport]}`;
      tip.innerHTML = `<strong></strong><span class="hh-tip-v"></span><span class="hh-tip-s"></span>`;
      tip.querySelector("strong").textContent = `${D.names[i]} v ${D.names[j]}`;
      tip.querySelector(".hh-tip-v").textContent = `${Math.round(100 * w / n)}% · ${w} won${d ? `, ${d} drawn` : ""}, ${l} lost of ${n}` + (lv ? ` · ${lv} decided at a level score` : "");
      tip.querySelector(".hh-tip-s").textContent = scope;
      tip.hidden = false;
      const r = td.getBoundingClientRect(), h = root.getBoundingClientRect();
      const x = Math.min(Math.max(8, r.left - h.left + r.width / 2 - tip.offsetWidth / 2), h.width - tip.offsetWidth - 8);
      tip.style.left = x + "px"; tip.style.top = r.top - h.top - tip.offsetHeight - 8 + "px";
    };
    root.addEventListener("mouseover", (e) => { const td = e.target.closest("td[data-hh]"); td ? show(td) : hide(); });
    root.addEventListener("mouseleave", hide);
    root.addEventListener("focusin", (e) => { const td = e.target.closest("td[data-hh]"); td ? show(td) : hide(); });
    root.addEventListener("focusout", hide);
    root.querySelector(".hh-scroll").addEventListener("scroll", hide, { passive: true });
    draw();
  });
});

/* sports wall (SPORTWALL 12-01): the rows drift by CSS (compositor only); this file only decides which tiles' videos
   load and play. Posters paint first: no video is requested before the page's load event. Then a tile's full clip
   (preload none -> src set on demand, streamed by range requests) starts once the tile is on screen (or 160 px from
   its edge), one start at a time (staggered: the next waits for "playing" or 450 ms), at most 14 at once (phones 4);
   a tile that leaves the screen pauses (phones also drop its source, to free the decoder). Everything pauses while the
   wall is off screen or the tab is hidden. Reduced motion or Save-Data: posters only (reduced motion also stops the
   drift, CSS). Phones fold the third row into the first two (all 18 sports, two rows). Hover or keyboard focus pauses
   that row (CSS); a focused tile is brought into view first. */
document.addEventListener("DOMContentLoaded", () => {
  const sw = document.querySelector("[data-sw]"); if (!sw) return;
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const saver = !window.EO_MAXQ && !!(navigator.connection && navigator.connection.saveData);
  const phone = matchMedia("(max-width: 760px)").matches;
  const rows = $$(".sw-row", sw);
  if (phone && !reduced && rows.length === 3) {  // fold row 3 into rows 1 and 2, in both copies (the loop stays exact)
    const t3 = $$(".sw-t", rows[2]), n = t3.length / 2, half = Math.ceil(n / 2);
    [rows[0], rows[1]].forEach((r, k) => {
      const tr = r.querySelector(".sw-track"), own = $$(".sw-t", tr), m = own.length / 2;
      const take = k === 0 ? [0, half] : [half, n];
      t3.slice(take[0], take[1]).forEach((t) => tr.insertBefore(t, own[m]));
      t3.slice(n + take[0], n + take[1]).forEach((t) => tr.appendChild(t));
    });
    sw.classList.add("is-folded");
  }
  if (reduced) return;
  // keyboard: bring a focused tile into view (its row pauses by CSS :focus-within)
  rows.forEach((r) => r.addEventListener("focusin", (e) => {
    const t = e.target.closest(".sw-t"), tr = r.querySelector(".sw-track"), a = tr.getAnimations && tr.getAnimations()[0];
    if (!t || !a) return;
    const half = tr.scrollWidth / 2, x = Math.max(0, t.offsetLeft - (r.clientWidth - t.offsetWidth) / 2) % half;
    const p = r.classList.contains("sw-row--r") ? 1 - x / half : x / half, d = a.effect.getTiming().duration;
    a.currentTime = p * d;
  }));
  if (saver) return;
  const MAX = phone ? 4 : 14, tiles = $$(".sw-t", sw).filter((t) => t.querySelector("video"));
  const near = new Set(), playing = new Set();
  let on = false, ready = false, busy = false, queue = [];
  const stop = (t) => {
    const v = t.querySelector("video");
    v.pause(); t.classList.remove("is-playing"); playing.delete(t);
    if (phone && v.getAttribute("src")) { v.removeAttribute("src"); v.load(); }
  };
  const next = () => {
    if (busy || !queue.length) return;
    const t = queue.shift();
    if (!on || !near.has(t) || playing.has(t) || playing.size >= MAX || document.hidden) { next(); return; }
    const v = t.querySelector("video");
    busy = true; playing.add(t);
    let done = false;
    const go = () => { if (done) return; done = true; busy = false; next(); };
    v.addEventListener("playing", () => { t.classList.add("is-playing"); go(); }, { once: true });
    setTimeout(go, 450);
    if (!v.getAttribute("src")) v.src = v.dataset.swSrc;
    v.play().catch(() => { playing.delete(t); go(); });
  };
  const plan = () => {
    if (!ready) return;
    [...playing].forEach((t) => { if (!on || !near.has(t) || document.hidden) stop(t); });
    if (!on || document.hidden) { queue = []; return; }
    queue = tiles.filter((t) => near.has(t) && !playing.has(t));
    next();
  };
  const io = new IntersectionObserver((es) => { es.forEach((e) => (e.isIntersecting ? near.add(e.target) : near.delete(e.target))); plan(); },
    { rootMargin: "0px 160px" });
  tiles.forEach((t) => io.observe(t));
  new IntersectionObserver(([e]) => { on = e.isIntersecting; sw.classList.toggle("is-off", !on); plan(); }).observe(sw);
  document.addEventListener("visibilitychange", plan);
  const begin = () => { ready = true; plan(); };
  if (document.readyState === "complete") setTimeout(begin, 0); else addEventListener("load", () => setTimeout(begin, 0), { once: true });
});

/* sports wall, round 2 (SPORTWALL 12-01b; src/sportwall2.py): pitch / lanes / window / board. Same loading rules as
   above (posters first, nothing before load, only what is on screen), plus: a tile gets a <video> only while it plays
   (created on start, removed on stop, so no decoder is held by a tile off screen); the tiles nearest the variant's
   focus point play first, up to data-cap (phones 3, board phones 2), re-planned once a second while the rows drift;
   tiles drawn smaller than 120 px (far end of the floor) stay posters. Candidates come from the tiles' drawn boxes
   (getBoundingClientRect, which includes the 3D transforms), checked once a second. Board: a tally moves "on air" one screen every
   3.5 s. Pitch: the opening (inline script in the section sets .is-open before first paint) pulls back from the clip
   in the middle once the first clip plays, once per visit; any key, wheel, touch or Skip ends it at once. Pointer
   parallax on the floor (pitch) through two CSS variables, at most once per frame. */
document.addEventListener("DOMContentLoaded", () => {
  const sw = document.querySelector("[data-sw2]"); if (!sw) return;
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const style = sw.dataset.sw2;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const saver = !window.EO_MAXQ && !!(navigator.connection && navigator.connection.saveData);
  const phone = matchMedia("(max-width: 760px)").matches;
  const tiles = $$(".sw-t[data-sw-src]", sw);
  const cap = phone ? (style === "board" ? 2 : 3) : +sw.dataset.cap || 8;
  const playing = new Set();
  let on = true, ready = false;
  const start = (t) => {
    if (playing.has(t)) return;
    const v = document.createElement("video");
    v.muted = true; v.loop = true; v.playsInline = true; v.preload = "auto";
    v.setAttribute("muted", ""); v.setAttribute("playsinline", ""); v.setAttribute("aria-hidden", "true"); v.tabIndex = -1;
    v.addEventListener("playing", () => t.classList.add("is-playing"), { once: true });
    v.src = t.dataset.swSrc;
    t.insertBefore(v, t.querySelector(".sw-cap"));
    playing.add(t);
    v.play().catch(() => {});
  };
  const stop = (t) => {
    const v = t.querySelector("video");
    t.classList.remove("is-playing", "is-air"); playing.delete(t);
    if (v) { v.pause(); v.removeAttribute("src"); v.load(); v.remove(); }
  };
  const stopAll = () => [...playing].forEach(stop);

  // keyboard: a focused tile comes into view (its row or lane pauses by CSS)
  sw.addEventListener("focusin", (e) => {
    const t = e.target.closest(".sw-t"); if (!t) return;
    const tr = t.closest(".sw-track, .swl-track"), a = tr && tr.getAnimations && tr.getAnimations()[0];
    if (a) {
      const vert = tr.classList.contains("swl-track"), half = (vert ? tr.scrollHeight : tr.scrollWidth) / 2;
      const box = tr.parentElement, x = Math.max(0, (vert ? t.offsetTop - box.clientHeight / 2 : t.offsetLeft - (innerWidth - t.offsetWidth) / 2)) % half;
      const rev = tr.closest(".sw-row--r, .swl-lane--down"), d = a.effect.getTiming().duration;
      a.currentTime = (rev ? 1 - x / half : x / half) * d;
    }
    if (ready && !reduced && !saver && on) { if (playing.size >= cap) stop([...playing][0]); start(t); if (style === "board") t.classList.add("is-air"); }
  });
  if (reduced) return;

  // pitch: the opening pull-back and the pointer parallax
  if (style === "pitch") {
    const skip = sw.querySelector(".swp-skip");
    const end = () => {
      if (!sw.classList.contains("is-open")) return;
      sw.classList.add("is-going"); sw.classList.remove("is-open"); skip.hidden = true;
      try { sessionStorage.setItem("eo-sw-open", "1"); } catch (e) {}
      setTimeout(() => sw.classList.remove("is-going"), 2400);
    };
    if (sw.classList.contains("is-open")) {
      skip.hidden = false; skip.addEventListener("click", end);
      ["wheel", "keydown", "touchstart", "pointerdown"].forEach((k) => addEventListener(k, end, { once: true, passive: true }));
      sw.addEventListener("eo:first", () => setTimeout(end, 1300), { once: true });
      setTimeout(end, 4000);  // the clip may never start (data saver, slow link): pull back anyway
    }
    if (matchMedia("(pointer: fine)").matches) {
      let raf = 0, mx = 0, my = 0;
      sw.addEventListener("pointermove", (e) => {
        mx = e.clientX / innerWidth * 2 - 1; my = e.clientY / innerHeight * 2 - 1;
        if (!raf) raf = requestAnimationFrame(() => { raf = 0; sw.style.setProperty("--mx", mx.toFixed(3)); sw.style.setProperty("--my", my.toFixed(3)); });
      }, { passive: true });
    }
  }
  if (saver) return;

  // where each variant looks first
  const focus = () => style === "lanes" ? [innerWidth * 0.7, innerHeight * 0.5] : [innerWidth / 2, innerHeight * (style === "pitch" ? 0.55 : 0.5)];
  const plan = () => {
    if (!ready) return;
    if (!on || document.hidden) { stopAll(); return; }
    if (style === "board") return;
    const [fx, fy] = focus(), H = innerHeight;
    const ranked = tiles.map((t) => { const r = t.getBoundingClientRect(); return [t, r]; })
      .filter(([, r]) => r.width >= 120 && r.bottom > 0 && r.top < H && r.right > 0 && r.left < innerWidth)
      .map(([t, r]) => [t, Math.hypot(r.left + r.width / 2 - fx, r.top + r.height / 2 - fy)])
      .sort((a, b) => a[1] - b[1]).map((x) => x[0]);
    const want = new Set(ranked.slice(0, cap)), keep = new Set(ranked.slice(0, cap + 2));
    [...playing].forEach((t) => { if (!keep.has(t) && t !== document.activeElement) stop(t); });
    let k = 0;
    ranked.slice(0, cap).forEach((t) => { if (!playing.has(t) && playing.size < cap) setTimeout(() => { if (want.has(t) && on && playing.size < cap) start(t); }, 250 * k++); });
  };
  new IntersectionObserver(([e]) => { on = e.isIntersecting; sw.classList.toggle("is-off", !on); plan(); if (on && style === "board") tally(); }).observe(sw);
  document.addEventListener("visibilitychange", () => { plan(); if (!document.hidden && style === "board") tally(); });

  // board: the tally
  let tq = 0, tt = 0;
  const tally = () => {
    clearTimeout(tt);
    if (!ready || !on || document.hidden) { stopAll(); return; }
    const order = tiles.filter((t) => !playing.has(t));
    while (playing.size >= cap) stop([...playing][0]);
    const t = order[tq++ % order.length]; if (t) { start(t); t.classList.add("is-air"); }
    tt = setTimeout(tally, playing.size < cap ? 500 : 3500);
  };
  if (style === "board") tiles.forEach((t) => t.addEventListener("mouseenter", () => {
    if (!ready || playing.has(t)) return; if (playing.size >= cap) stop([...playing][0]); start(t); t.classList.add("is-air");
  }));

  const begin = () => {
    ready = true;
    if (style === "board") { tally(); return; }
    if (style === "pitch" && sw.classList.contains("is-open")) {  // the clip in the middle first
      const t = document.elementsFromPoint(innerWidth / 2, innerHeight / 2).map((el) => el.closest(".sw-t[data-sw-src]")).find(Boolean);
      if (t) { start(t); t.querySelector("video").addEventListener("playing", () => sw.dispatchEvent(new Event("eo:first")), { once: true }); }
      else sw.dispatchEvent(new Event("eo:first"));
    }
    plan(); setInterval(plan, 1000);
  };
  if (document.readyState === "complete") setTimeout(begin, 0); else addEventListener("load", () => setTimeout(begin, 0), { once: true });
});

/* sports wall, round 3 (SPORTWALL 12-01c; src/sportwall3.py): flat / floor, static / drift. Every sport once.
   Playback takes turns: up to 6 tiles play at once (phones 2), started one at a time 0.4 s apart; every 6 s the tile
   that has played longest fades out (0.8 s) and the visible tile that has waited longest fades in, so each tile plays
   ~36 s (most clips once through) and rests. Only tiles on screen and drawn at least 110 px wide take part. A <video>
   exists only while its tile plays. Nothing before the load event, nothing off screen or in a hidden tab; reduced
   motion or Save-Data: posters only. Flat drift: each row pans by exactly its overflow at 4.5 px/s on average (eased
   ping-pong, rows out of phase; the floor's pans are set in CSS). Parallax (data-parallax="1"): pointer (and scroll on
   the floor) through CSS variables, at most once per frame. Soft settle (floor, .is-settle): released after load. */
document.addEventListener("DOMContentLoaded", () => {
  const sw = document.querySelector("[data-sw3]"); if (!sw) return;
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const base = sw.dataset.sw3, drift = sw.dataset.motion === "drift", px = sw.dataset.parallax === "1";
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const saver = !window.EO_MAXQ && !!(navigator.connection && navigator.connection.saveData);
  const phone = matchMedia("(max-width: 760px)").matches;
  const SPEED = 4.5, CAP = phone ? 2 : 6, TURN = 6000;
  const rows = $$(".sw3-row", sw);

  // flat drift: pan = the row's overflow (so the end tiles come fully into view), duration from the speed
  const sizePans = () => {
    if (!drift || base !== "flat") return;
    rows.forEach((r, k) => {
      const tr = r.querySelector(".sw3-track"), pan = Math.max(0, (tr.scrollWidth - r.clientWidth) / 2 + 8), dur = Math.max(20, 2 * pan / SPEED);
      tr.style.setProperty("--pan", pan.toFixed(0) + "px"); tr.style.setProperty("--dur", dur.toFixed(0) + "s");
      tr.style.setProperty("--delay", (-dur * [0.15, 0.55, 0.85][k % 3]).toFixed(0) + "s");
    });
  };
  sizePans(); addEventListener("resize", sizePans);

  // keyboard: a focused tile comes into view (drift: the row stops at that tile until focus leaves it)
  if (drift) rows.forEach((r) => {
    const tr = r.querySelector(".sw3-track");
    r.addEventListener("focusin", (e) => {
      const t = e.target.closest(".sw-t"); if (!t) return;
      const rr = r.getBoundingClientRect(), tt = t.getBoundingClientRect(), now = new DOMMatrix(getComputedStyle(tr).transform).m41;
      tr.style.animation = "none";
      tr.style.transform = `translate3d(${now + (rr.left + rr.width / 2) - (tt.left + tt.width / 2)}px,0,0)`;
    });
    r.addEventListener("focusout", (e) => { if (!r.contains(e.relatedTarget)) { tr.style.animation = ""; tr.style.transform = ""; } });
  });
  if (reduced) { sw.classList.remove("is-settle"); return; }

  // parallax
  if (px) {
    let raf = 0, mx = 0, my = 0;
    const put = () => { raf = 0; sw.style.setProperty("--mx", mx.toFixed(3)); sw.style.setProperty("--my", my.toFixed(3));
      sw.style.setProperty("--sy", Math.min(1, Math.max(0, scrollY / innerHeight)).toFixed(3)); };
    if (matchMedia("(pointer: fine)").matches) sw.addEventListener("pointermove", (e) => { mx = e.clientX / innerWidth * 2 - 1; my = e.clientY / innerHeight * 2 - 1; if (!raf) raf = requestAnimationFrame(put); }, { passive: true });
    addEventListener("scroll", () => { if (!raf && scrollY < innerHeight * 1.2) raf = requestAnimationFrame(put); }, { passive: true });
  }

  // turns
  const tiles = $$(".sw-t[data-sw-src]", sw);
  const byRow = rows.map((r) => $$(".sw-t[data-sw-src]", r)), order = [];
  for (let i = 0; i < Math.max(...byRow.map((x) => x.length)); i++) byRow.forEach((r) => { if (r[i]) order.push(r[i]); });  // spread over the rows
  const playing = new Map(), last = new Map();   // tile -> start time; tile -> last stop time
  let on = true, ready = false, lastTurn = 0, busy = false;
  const visible = (t) => { const r = t.getBoundingClientRect(); return r.width >= 110 && r.right > 0 && r.left < innerWidth && r.bottom > 0 && r.top < innerHeight; };
  const start = (t) => {
    if (playing.has(t)) return;
    const v = document.createElement("video");
    v.muted = true; v.loop = true; v.playsInline = true; v.preload = "auto";
    v.setAttribute("muted", ""); v.setAttribute("playsinline", ""); v.setAttribute("aria-hidden", "true"); v.tabIndex = -1;
    v.addEventListener("playing", () => t.classList.add("is-playing"), { once: true });
    v.src = t.dataset.swSrc; t.insertBefore(v, t.querySelector(".sw-cap"));
    playing.set(t, performance.now()); v.play().catch(() => {});
  };
  const stop = (t, now) => {
    const v = t.querySelector("video");
    playing.delete(t); last.set(t, performance.now()); t.classList.remove("is-playing");
    if (!v) return;
    const drop = () => { v.pause(); v.removeAttribute("src"); v.load(); v.remove(); };
    if (now) drop(); else setTimeout(() => { if (!playing.has(t)) drop(); }, 850);
  };
  const waiting = () => order.filter((t) => !playing.has(t) && visible(t)).sort((a, b) => (last.get(a) || 0) - (last.get(b) || 0));
  const tick = () => {
    if (!ready) return;
    if (!on || document.hidden) { [...playing.keys()].forEach((t) => stop(t, true)); return; }
    [...playing.keys()].forEach((t) => { if (!visible(t) && t !== document.activeElement) stop(t); });
    const now = performance.now(), w = waiting();
    if (playing.size >= CAP && w.length && now - lastTurn >= TURN) {  // hand over: the longest-playing tile rests
      const oldest = [...playing.entries()].sort((a, b) => a[1] - b[1])[0][0];
      stop(oldest); lastTurn = now;
    }
    if (playing.size < CAP && w.length && !busy) { busy = true; start(w[0]); setTimeout(() => { busy = false; tick(); }, 400); }
  };
  tiles.forEach((t) => t.addEventListener("mouseenter", () => {
    if (!ready || !on || playing.has(t)) return;
    if (playing.size >= CAP) stop([...playing.entries()].sort((a, b) => a[1] - b[1])[0][0]);
    start(t);
  }));
  new IntersectionObserver(([e]) => { on = e.isIntersecting; sw.classList.toggle("is-off", !on); tick(); }).observe(sw);
  document.addEventListener("visibilitychange", tick);
  const begin = () => {
    ready = true;
    if (sw.classList.contains("is-settle")) {
      requestAnimationFrame(() => sw.classList.remove("is-settle"));
      try { sessionStorage.setItem("eo-sw-open", "1"); } catch (e) {}
    }
    if (saver) return;
    lastTurn = performance.now(); tick(); setInterval(tick, 1000);
  };
  if (document.readyState === "complete") setTimeout(begin, 0); else addEventListener("load", () => setTimeout(begin, 0), { once: true });
});
