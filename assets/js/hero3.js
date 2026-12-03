/* Home hero, variants A / B (SITECL 12-03; src/hero3.py). One clock: the video. Each clip plays its span [in, out]
   from a short span file with a keyframe at 0 (no seek): the HD span (cut from the 1440p master) on large screens, the
   720p span on phones. A pick answers in the same frame: strip, name and bar change at once, the target's still (its
   first frame) fades in over 150 ms, and the video starts under it: the HD span when it is already cached, else the
   720p span, which hands over to the HD span at a matching frame as soon as that can play (point 10). */
(() => {
  const root = document.querySelector("[data-hero3]");
  if (!root) return;
  const clips = JSON.parse(root.querySelector("[data-hero3-clips]").textContent);
  const vids = [...root.querySelectorAll(".h3-v")], ov = root.querySelector(".h3-ov");
  const track = root.querySelector("[data-h3-track]");
  const nameEl = root.querySelector("[data-h3-name]"), nowIc = root.querySelector(".h3-now-ic");
  const resume = root.querySelector("[data-h3-resume]");
  // telemetry line as in the default hero (point 11): REPLAY, the sport, and T+ = the clip's own time, from 0 at each switch
  const tName = root.querySelector("[data-t-name]"), tClock = root.querySelector("[data-t-clock]"), tKind = root.querySelector("[data-t-kind]");
  // the label (point 17): REAL TIME where the clip plays at 1x, the speed (0.5×, 2×, 3×) inside a passage that does not,
  // REPLAY for a clip whose speed map is not known
  // (speed null = not established: no label, only the sport and the clock; Chi 12-03)
  const kindAt = (c, x) => { if (!c.speed) return ""; const p = c.speed.find(([a, b]) => x >= a && x < b); return p ? p[2] : "REAL TIME"; };
  const pad = (n) => String(Math.floor(n)).padStart(2, "0");
  const fmt = (x) => `${pad(x / 60)}:${pad(x % 60)}.${pad((x % 1) * 100)}`;
  // variant A: every sport of the reel in a fixed-order strip that scrolls; any sport can be picked and the reel
  // continues from it. Variant B: a rotating queue; a pick pins that sport (Auto resumes).
  const strip = root.querySelector(".h3-strip"), FIXED = strip.classList.contains("h3-strip--a");
  const tw = root.querySelector(".h3-track-w");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  // large screen = site.js's rule (EO.wantHD); the same rule here when this script runs before site.js has loaded
  // HD = any desktop-size window (CSS width >= 1024, point 14); phones, data saver and 2g / 3g links stay on 720p
  const slowLink = () => { const n = navigator.connection || {}; return !!n.saveData || /2g|3g/.test(n.effectiveType || ""); };
  const MAXQ = !!window.EO_MAXQ;   // preview builds (src/maxq.py): HD spans and full stills from the start, no speed gates
  const wantHD = () => MAXQ || (!slowLink() && innerWidth >= 1024);
  const PRELOAD_S = 4, SLIDE_MS = 350;
  let i = 0, ui = 0, cur = 0, pinned = false, visible = true, userScrollT = 0;
  let token = 0, nextReady = -1, loadingFor = -1, handing = false;
  let upTok = 0, upWait = null, upBusy = false;   // the 720p -> HD hand-over after a pick
  // link speed (VIDPERF 12-03): measured from the first still and from every prefetch (body bytes over body time, so the
  // round trip does not count); HD at >= 10 Mbit/s, the slow-link mode below 3 Mbit/s or with data saver
  const FAST = 10, SLOW = 3;   // 12-03 deploy review: HD spans re-encoded to ~4 Mbit/s (crf 22), so 10 Mbit/s carries them with headroom
  let bw = 0, blocked = false, started = false;
  const saveData = () => !!(navigator.connection || {}).saveData;
  const slowMode = () => !MAXQ && (saveData() || (bw > 0 && bw < SLOW));
  let bwW = 0;   // the weight behind bw (the first still counts little, video downloads count fully)
  const note = (mbps, w = 1) => { if (!(mbps > 0)) return; const W = Math.min(1, bwW); bw = W ? (bw * W * 0.5 + mbps * w) / (W * 0.5 + w) : mbps; bwW = Math.max(bwW, w); window.EO_BW = bw; onSpeed(); };
  try {   // the first still (preloaded with the page): its transfer gives a first estimate before any video byte
    const want = new URL(clips[0].poster, location.href).href;
    // request to last byte (a small file's body alone says little about the link); a weak first guess, video readings win
    const use = (pe) => { if (pe.name === want && pe.encodedBodySize > 50000 && pe.responseEnd > pe.requestStart) note(pe.encodedBodySize * 8 / (pe.responseEnd - pe.requestStart) / 1000, 0.25); };
    new PerformanceObserver((l) => l.getEntries().forEach(use)).observe({ type: "resource", buffered: true });
  } catch (e) {}

  const items = [...track.children];
  // the progress line: A = the line under the open cell's name (one per cell); B = the line under the now-playing name
  const qbars = items.map((b) => b.querySelector("[data-h3-qbar]"));
  const oneBar = root.querySelector("[data-h3-bar]");
  const barOf = (k) => (FIXED ? qbars[k] : oneBar);
  const order = () => { if (FIXED) return; for (let k = 1; k <= items.length; k++) track.appendChild(items[(ui + k) % items.length]); };
  const follow = () => {
    if (!FIXED || Date.now() - userScrollT < 5000) return;
    const it = items[ui], prev = items[ui - 1];
    tw.scrollTo({ left: Math.max(0, (prev ? prev.offsetLeft : it.offsetLeft) - track.offsetLeft), behavior: reduced ? "auto" : "smooth" });
  };
  const setNow = (k) => {   // the strip, name and bar: shown at once for k (the clip that is or will be on screen)
    ui = k;
    const c = clips[k];
    if (nameEl) nameEl.textContent = c.name;
    if (tName) tName.textContent = c.name.toUpperCase();
    const pic = items[k].querySelector("svg.h3-pic");
    if (nowIc) nowIc.innerHTML = pic ? pic.outerHTML.replace("h3-pic", "") : "";
    items.forEach((b, j) => { b.classList.toggle("is-on", j === k); if (j === k) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current"); });
    if (resume) resume.hidden = !pinned;
    follow();
    if (FIXED) setTimeout(follow, 300);   // again once the cell has opened (its width animates 280 ms)
  };
  const slide = () => {
    if (FIXED) return;
    const first = track.firstElementChild;
    if (!first || reduced) { order(); return; }
    const step = first.getBoundingClientRect().width + parseFloat(getComputedStyle(track).columnGap || 0);
    track.style.transition = `transform ${SLIDE_MS}ms cubic-bezier(.4,0,.2,1)`;
    track.style.transform = `translateX(${-step}px)`;
    setTimeout(() => { track.style.transition = "none"; track.style.transform = ""; order(); }, SLIDE_MS + 20);
  };

  // ---- warm-up: the small stills of every sport first (~150 kB in all), then the span files of the next, previous
  // and second-next sport, one at a time so they never split the link with the clip on screen; a pick cancels them
  const warmed = new Set(), wq = [];
  let wAbort = null, wBusy = false;
  const lqImgs = [];
  // stills for picks: on phones the small ones (~11 kB each; the first screenful at once, the rest 4 s later); on large
  // screens the full ones (the HD master's first frame, 100-260 kB), one at a time from the nearest sports outward, so a
  // pick shows a sharp still at once; the small one only stands in while a full one is still loading
  const fullOk = new Set();
  const warmStills = () => {
    const one = (c) => { if (c.lq) { const im = new Image(); im.decoding = "async"; im.src = c.lq; lqImgs.push(im); } };
    clips.slice(0, 8).forEach(one);
    const later = () => (blocked ? setTimeout(later, 1000) : clips.slice(8).forEach(one)); setTimeout(later, 4000);
    if (!wantHD()) return;
    let tries = 0;
    const order = clips.map((_, k) => k).sort((a, b) => Math.min(a, clips.length - a) - Math.min(b, clips.length - b));
    const next = () => { if (blocked) return void setTimeout(next, 1000); const k = order.shift(); if (k === undefined) return; const im = new Image(); im.src = clips[k].poster;
      im.decode().then(() => fullOk.add(k), () => {}).finally(next); };
    const go = () => (MAXQ || bw >= FAST ? next() : ++tries < 15 ? setTimeout(go, 2000) : 0);   // full stills only on a fast link
    setTimeout(go, 1500);
  };
  const pump = () => {
    if (wBusy || !wq.length) return;
    const url = wq.shift();
    if (warmed.has(url)) return pump();
    wBusy = true; wAbort = new AbortController();
    let t1 = 0;
    fetch(url, { priority: "low", signal: wAbort.signal, headers: { Range: "bytes=0-" } }).then((r) => { t1 = performance.now(); return r.arrayBuffer(); }).then((ab) => {
      warmed.add(url);
      const ms = performance.now() - t1;
      if (ab.byteLength > 300000 && ms > 0) note(ab.byteLength * 8 / ms / 1000);
    }, () => {}).finally(() => { wBusy = false; wAbort = null; pump(); });
  };
  const warm = (k, first, hd) => {
    const c = clips[(k + clips.length) % clips.length], url = hd && c.hdspan ? c.hdspan : c.span;
    if (!url || warmed.has(url)) return; first ? wq.unshift(url) : wq.push(url); pump();
  };
  // one prefetch at a time (VIDPERF): the next clip, at the quality the link allows, loads in the spare element once the
  // clip on screen is fully buffered, so it has the link to itself (its download is also the speed estimate)
  let wDelay = 0;
  const bufEnd = (v) => { try { return v.buffered.length ? v.buffered.end(v.buffered.length - 1) : 0; } catch (e) { return 0; } };
  const buffered = (v) => bufEnd(v) >= (v.duration || 1e9) - 0.2;
  const warmAround = (k) => {
    wq.length = 0; clearTimeout(wDelay);
    let n = 0;
    const go = () => {
      if (blocked) return;
      // the next clip loads once the one on screen is buffered AND has played 2 s (12-03: its start gets the link first)
      const v = vids[cur], played = (v.currentTime || 0) - (v.__in || 0) >= 2;
      if (((buffered(v) && played) || ++n > 80) && !upBusy && !handing) loadNext((k + 1) % clips.length); else wDelay = setTimeout(go, 100);
    };
    go();
  };
  const cancelWarm = () => { wq.length = 0; clearTimeout(wDelay); if (wAbort) wAbort.abort(); };

  // ---- load clip k into el ("hd": HD span, "web": 720p span; either falls back to the other, then to the whole clip
  // seeked to the in-point); resolves when it can play
  const srcOf = (c, mode) => (mode === "hd" ? c.hdspan || c.span : c.span || c.hdspan) || null;
  const prepare = (el, k, mode) => new Promise((ok) => {
    const c = clips[k], span = srcOf(c, mode);
    el.__in = span ? 0 : c.in; el.__k = k; el.__hd = !!(span && span === c.hdspan);
    el.poster = c.poster; el.preload = "auto"; el.loop = false;
    let done = false, meas = () => {};
    const fin = () => { if (!done) { done = true; meas(true); ok(); } };
    const onMeta = () => {
      if (el.__in > 0.01) { el.addEventListener("seeked", () => (el.readyState >= 3 ? fin() : el.addEventListener("canplay", fin, { once: true })), { once: true }); el.currentTime = el.__in; }
      else if (el.readyState >= 3) fin(); else el.addEventListener("canplay", fin, { once: true });
    };
    el.addEventListener("loadedmetadata", onMeta, { once: true });
    // the speed estimate from this download: bytes so far (file size x buffered fraction) over the time since the request
    const size = span ? (span === c.hdspan ? c.hdB : c.spanB) : 0, t0 = performance.now();
    let noted = false;
    meas = (atStart) => {   // at canplay: a slow start (over 1.2 s) already tells a slow link
      if (noted || !size || el.__k !== k) return;
      const frac = Math.min(1, bufEnd(el) / (el.duration || 1e9)), ms = performance.now() - t0, b = size * frac;
      // at canplay the buffered range is a poor byte count (the first group of frames); a start that took over 1 s is
      // read as at most what 60 kB in that time would give
      if (atStart === true && ms > 1000) { noted = true; el.removeEventListener("progress", meas); note(Math.max(b, 60000) * 8 / ms / 1000); return; }
      if ((frac >= 0.98 && b > 300000) || (ms > 1200 && b > 150000)) { noted = true; el.removeEventListener("progress", meas); note(b * 8 / ms / 1000); }
    };
    el.addEventListener("progress", meas);
    // a device that cannot decode the 2560x1440 file (old phones): the 720p span on a decode error only, never by speed
    el.addEventListener("error", () => { if (el.__k === k && el.__hd && c.span && !done) { el.__hd = false; el.src = c.span; el.load(); } }, { once: true });
    el.src = span || (wantHD() && c.hd ? c.hd : c.web); el.load();
  });
  const autoMode = () => (MAXQ || (wantHD() && bw >= FAST) ? "hd" : "web");

  // ---- after a pick that started on the 720p span: load the HD span in the spare element, seek it 0.4 s ahead of the
  // picture, and swap (no fade) when the playing span reaches that time, so the step is one matching frame
  const upgrade = (k, tries = 0) => {
    const c = clips[k], t = token, up = ++upTok, spare = vids[1 - cur], act = vids[cur];
    if (!c.hdspan || act.__hd || tries > 2) { upBusy = false; warmAround(k); return; }
    upWait = null; upBusy = true; loadingFor = -1; nextReady = -1;   // the spare is taken for the hand-over
    prepare(spare, k, "hd").then(() => {
      if (t !== token || up !== upTok) return;
      const T0 = (act.currentTime || 0) + 0.4;
      if (T0 >= c.out - c.in - PRELOAD_S) { upBusy = false; warmAround(k); return; }   // too late in the span: the next clip takes the spare
      spare.addEventListener("seeked", () => { if (t === token && up === upTok) upWait = { el: spare, T0, k, t, up, tries }; }, { once: true });
      spare.currentTime = T0;
    });
  };
  const upTick = () => {   // called from the clock
    const w = upWait, act = vids[cur];
    if (!w || handing) return;
    if (w.t !== token || w.up !== upTok) { upWait = null; return; }
    const now = act.currentTime || 0;
    if (now > w.T0 + 0.05) { upWait = null; upgrade(w.k, w.tries + 1); return; }   // the seek came too late: again
    if (now < w.T0 - 0.017) return;
    upWait = null;
    const sp = w.el;
    sp.play().catch(() => {});
    const swap = () => {
      if (w.t !== token || w.up !== upTok) return;
      sp.classList.add("h3-cut"); act.classList.add("h3-cut");
      act.classList.remove("is-on"); sp.classList.add("is-on"); cur = 1 - cur;
      act.pause(); act.removeAttribute("src"); act.load();
      setTimeout(() => { sp.classList.remove("h3-cut"); act.classList.remove("h3-cut"); }, 60);
      upBusy = false; warmAround(w.k);
    };
    if (sp.requestVideoFrameCallback) sp.requestVideoFrameCallback(() => swap()); else sp.addEventListener("playing", swap, { once: true });
  };

  const loadNext = (k) => {
    if (loadingFor === k) return;
    loadingFor = k; nextReady = -1; upTok++; upWait = null; upBusy = false;
    const t = token, el = vids[1 - cur];
    prepare(el, k, autoMode()).then(() => { if (t === token && loadingFor === k) nextReady = k; });
  };

  // ---- hand over to clip k (auto: cross-fade 600 ms; pick: the still is already up, the video starts under it)
  const handOver = (k, pick) => {
    const t = ++token, next = vids[1 - cur];
    handing = true; upTok++; upWait = null; upBusy = false;
    const c = clips[k], mode = pick ? (MAXQ || (wantHD() && c.hdspan && warmed.has(c.hdspan)) ? "hd" : "web") : autoMode();
    const go = () => {
      if (t !== token) return;
      next.play().catch(() => {});
      const swap = () => {
        if (t !== token) return;
        const old = vids[cur];
        if (pick) { next.classList.add("h3-cut"); old.classList.add("h3-cut"); old.pause(); old.removeAttribute("src"); old.load(); }   // stop the old clip's download
        old.classList.remove("is-on"); next.classList.add("is-on");
        setTimeout(() => { old.pause(); old.classList.remove("h3-cut"); next.classList.remove("h3-cut"); }, pick ? 60 : 650);
        cur = 1 - cur; i = k; handing = false; loadingFor = -1; nextReady = -1;
        if (ov) requestAnimationFrame(() => ov.classList.remove("is-on"));
        if (!pick) { setNow(k); slide(); } else order();
        if (wantHD() && bw >= FAST && !next.__hd && clips[k].hdspan) upgrade(k);   // a fast link moves any 720p start to HD
        else warmAround(k);
      };
      if (next.requestVideoFrameCallback) next.requestVideoFrameCallback(() => swap()); else next.addEventListener("playing", swap, { once: true });
    };
    if (!pick && nextReady === k) go();
    else { loadingFor = k; nextReady = -1; prepare(next, k, mode).then(go); }
  };

  const pickNow = (k) => {   // same frame: strip, name, bar, still; then the video
    setNow(k);
    const b0 = barOf(k); if (b0) b0.style.transform = "scaleX(0)";
    cancelWarm();
    if (ov) {
      const c = clips[k];
      ov.dataset.k = k; ov.src = MAXQ || fullOk.has(k) || !c.lq ? c.poster : c.lq; ov.classList.add("is-on");
      if (!MAXQ && c.lq && !fullOk.has(k)) { const im = new Image(); im.src = c.poster; im.decode().then(() => { if (ov.dataset.k == k) ov.src = c.poster; }, () => {}); }
    }
    handOver(k, true);
  };

  // ---- the clock: one rAF loop reads the active video
  const tick = () => {
    upTick();
    const v = vids[cur], c = clips[i];
    if (v && c && !reduced) {
      const span = Math.max(0.1, c.out - c.in), t = (v.currentTime || 0) - (v.__in || 0);
      const bar = barOf(i);
      if (ui === i && bar) bar.style.transform = `scaleX(${Math.min(1, Math.max(0, t / span))})`;
      if (tClock) tClock.textContent = "T+" + fmt(ui === i ? Math.min(span, Math.max(0, t)) : 0);
      if (tKind) { const kd = kindAt(clips[ui], ui === i ? c.in + Math.max(0, t) : clips[ui].in); if (tKind.textContent !== kd) { tKind.textContent = kd; tKind.parentElement.hidden = !kd; } }
      if (!handing && visible && !document.hidden && !blocked) {
        if (pinned) { if (t >= span) v.currentTime = v.__in || 0; }
        else {
          const k = (i + 1) % clips.length, slow = slowMode();
          // the next clip is normally already loading (warmAround); at the latest 4 s before the end
          if (!upBusy && !slow && t >= span - PRELOAD_S) loadNext(k);
          if (t >= span || v.ended) {
            if (nextReady === k && (!slow || buffered(vids[1 - cur]))) handOver(k, false);   // slow link: only a fully downloaded span
            else {
              if (!v.paused) v.pause();   // hold the last frame of a finished span until the next clip is ready
              if (slow && ov && ov.dataset.k != k) {   // slow link: the next sport's still while its span downloads
                const c2 = clips[k]; setNow(k); ov.dataset.k = k; ov.src = c2.lq || c2.poster; ov.classList.add("is-on");
                if (loadingFor !== k) warmAround(i);
              }
            }
          }
        }
      }
    }
    requestAnimationFrame(tick);
  };

  // ---- interaction (no debounce: the click acts at once)
  items.forEach((b, k) => {
    let hv = 0;
    b.addEventListener("pointerenter", () => { hv = setTimeout(() => warm(k, true, MAXQ), 150); });   // the 720p span: a pick starts on it
    b.addEventListener("pointerleave", () => clearTimeout(hv));
    b.addEventListener("click", () => {
      if (FIXED) {
        if (k === ui) return;
        if (reduced) { i = k; setNow(k); vids[cur].poster = clips[k].poster; return; }
        userScrollT = 0; pickNow(k); return;
      }
      if (k === ui) { pinned = !pinned; setNow(k); return; }
      pinned = true;
      if (reduced) { i = k; setNow(k); vids[cur].poster = clips[k].poster; order(); return; }
      pickNow(k);
    });
  });
  if (resume) resume.addEventListener("click", () => { pinned = false; setNow(ui); });
  if (FIXED) {
    const step = () => (items[0] ? items[0].getBoundingClientRect().width + 4 : 50) * 3;
    root.querySelector("[data-h3-prev]").addEventListener("click", () => { userScrollT = Date.now(); tw.scrollBy({ left: -step(), behavior: "smooth" }); });
    root.querySelector("[data-h3-next]").addEventListener("click", () => { userScrollT = Date.now(); tw.scrollBy({ left: step(), behavior: "smooth" }); });
    ["wheel", "touchstart", "pointerdown"].forEach((e) => tw.addEventListener(e, () => { userScrollT = Date.now(); }, { passive: true }));
  }

  // ---- pause when hidden or scrolled away
  const playIfOk = () => { const v = vids[cur]; if (started && !reduced && visible && !document.hidden && !handing && !blocked) { const c = clips[i]; if ((v.currentTime || 0) - (v.__in || 0) < c.out - c.in) v.play().catch(() => {}); } };
  document.addEventListener("visibilitychange", () => (document.hidden ? vids[cur].pause() : playIfOk()));
  if ("IntersectionObserver" in window) new IntersectionObserver((es) => { visible = es[0].isIntersecting; visible ? playIfOk() : vids[cur].pause(); }, { threshold: 0.15 }).observe(root);

  // ---- a new speed estimate: on a fast link the clip on screen moves to HD at once (720p -> HD at a matching frame)
  function onSpeed() {
    if (!started || reduced) return;
    if (bw >= FAST && wantHD() && !vids[cur].__hd && !upBusy && !handing && !blocked && clips[i] && clips[i].hdspan) upgrade(i);
  }
  // ---- the film or any dialog open: the hero pauses and downloads nothing (VIDPERF N2)
  const setBlocked = (on) => {
    if (on === blocked) return;
    blocked = on;
    if (on) {
      cancelWarm(); vids[cur].pause();
      const sp = vids[1 - cur];
      if (loadingFor >= 0 && nextReady !== loadingFor) { sp.removeAttribute("src"); sp.load(); loadingFor = -1; nextReady = -1; }
      upTok++; upWait = null; upBusy = false;
    } else { playIfOk(); warmAround(i); }
  };
  const anyOpen = () => !!document.querySelector("dialog[open]");
  new MutationObserver(() => setBlocked(anyOpen())).observe(document.body, { attributes: true, attributeFilter: ["open"], subtree: true });

  // ---- start: the first clip from its span file, then warm the neighbours
  order(); setNow(0);
  if (reduced) return;
  // always the 720p span first (it starts fastest); a fast link then moves it to HD (onSpeed). On a slow link the first
  // still stays until the whole first span is downloaded (VIDPERF N7)
  const go0 = () => { vids[0].play().catch(() => {}); started = true; warmStills(); warmAround(0); onSpeed(); };
  prepare(vids[0], 0, MAXQ ? "hd" : "web").then(() => {
    if (!slowMode()) return go0();
    const wait = () => (buffered(vids[0]) ? go0() : setTimeout(wait, 200)); wait();   // slow link: the still until it is all here
  });
  requestAnimationFrame(tick);
})();
