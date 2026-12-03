// node tools/hero_posters.js <preview base URL> <clip id[@seconds]> ...  (playwright-core + a Chromium with H.264)
// The hero still of each clip = the browser's own decode of the frame where playback starts (frame 0, or the span's in-point),
// from the 2560x1440 master if present, else the 720p web file, drawn at 1920x1080 and saved as JPEG (quality 0.9) to
// assets/media/eo/img/hero/<id>[@<t>].jpg. Same decoder, same colour conversion: the still and the first video frame
// match (mean absolute difference about 1 of 255). SITECL 12-03.
const { chromium } = require("playwright-core");
const fs = require("fs");
const EXE = process.env.CHROME || (process.env.HOME + "/.cache/ms-playwright/chromium-1248/chrome-linux64/chrome");
const out = require("path").join(__dirname, "..", "assets", "media", "eo", "img", "hero");
(async () => {
  const [base, ...ids] = process.argv.slice(2);
  const b = await chromium.launch({ executablePath: EXE, args: ["--no-sandbox"] });
  const p = await b.newPage(); await p.goto(base + "assets/media/eo/img/hero/soccer_hsl_3v3.jpg");
  for (const arg of ids) {
    const [id, t] = arg.split("@");
    const url = await p.evaluate(async ([base, id, t]) => {
      const tryv = (src) => new Promise((ok) => { const v = document.createElement("video"); v.muted = true; v.preload = "auto"; v.src = src;
        v.onerror = () => ok(null);
        v.addEventListener("loadeddata", () => { if (t) { v.addEventListener("seeked", () => ok(v), { once: true }); v.currentTime = +t; } else ok(v); }, { once: true }); });
      const v = (await tryv(base + "assets/media/release/full/prev-" + id + "-1440p.mp4")) || (await tryv(base + "assets/media/eo/media/" + id + ".mp4"));
      const c = document.createElement("canvas"); c.width = 1920; c.height = 1080;
      const g = c.getContext("2d"); g.imageSmoothingQuality = "high"; g.drawImage(v, 0, 0, 1920, 1080);
      return c.toDataURL("image/jpeg", 0.9);
    }, [base, id, t || ""]);
    fs.writeFileSync(`${out}/${t ? id + "@" + t : id}.jpg`, Buffer.from(url.split(",")[1], "base64"));
    console.log(arg);
  }
  await b.close();
})();
