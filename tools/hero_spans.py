#!/usr/bin/env python3
"""hero_spans.py : cut each clip of site.json hero_playlist to its span [in, out] as a short 720p file with a keyframe
at 0 and every second, moov at the front, no audio: assets/media/eo/media/hero/<id>_<in>-<out>.mp4. The hero starts
these without a seek, so a click switches at once (SITECL 12-03, Chi). The source is the clip's 720p web file.
Also writes a small copy (480 px wide, ~25 kB) of each hero still to assets/media/eo/img/hero/lq/: the page fetches these
early, so a pick shows the target's first frame at once even on a slow phone link (the full still replaces it).
Run tools/hero_posters.js first (it writes the full stills)."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "media" / "eo" / "media" / "hero"
STILLS = ROOT / "assets" / "media" / "eo" / "img" / "hero"


def name(h: dict) -> str:
    return f'{h["id"]}_{float(h["in"]):g}-{float(h["out"]):g}.mp4'


def cut(src: Path, out: Path, t_in: float, t_out: float, crf: int) -> None:
    # an exact frame count (30 fps): a duration would let one frame of the next shot in when the out-point sits on a cut
    # (javelin 0-6.27 showed frame 188, the next shot's first frame; Chi 12-03)
    n = round((t_out - t_in) * 30)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t_in}", "-i", str(src), "-frames:v", str(n), "-an",
                    "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p",
                    "-g", "30", "-keyint_min", "30", "-sc_threshold", "0", "-movflags", "+faststart", str(out)], check=True)
    print(out.relative_to(ROOT), out.stat().st_size // 1024, "kB")


def cut_frames(src: Path, out: Path, frames: list, crf: int) -> None:
    """A reel clip made of several shots of its source (site.json "frames": [[first, last], ...] source frame numbers,
    30 fps; Chi 12-03, stunt car): the frames are joined in order, each shot cut exactly on its own boundaries."""
    sel = "+".join(f"between(n\\,{a}\\,{b})" for a, b in frames)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", f"select='{sel}',setpts=N/30/TB", "-an",
                    "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p",
                    "-r", "30", "-g", "30", "-keyint_min", "30", "-sc_threshold", "0", "-movflags", "+faststart", str(out)], check=True)
    print(out.relative_to(ROOT), out.stat().st_size // 1024, "kB")


HD_CRF = 22


def main(force: tuple = ()) -> None:
    """Per reel clip: the 720p span (phones, and the instant start of a pick) and, from the 2560x1440 master, the HD
    span (hd/, crf HD_CRF; large screens). Existing files are kept; "--hd" re-cuts every HD span.
    12-03 (deploy review): HD_CRF 17 -> 22 halves the bytes (soccer_hsl_3v3 12.4 -> 5.8 MB) at the same SSIM against the
    1440p master (0.976 v 0.977; a 100 % crop shows no difference), so 2560x1440 can be served on ordinary links."""
    (OUT / "hd").mkdir(parents=True, exist_ok=True)
    for h in json.loads((ROOT / "site.json").read_text())["hero_playlist"]:
        src = ROOT / "assets" / "media" / "eo" / "media" / f'{h["id"]}.mp4'
        if not src.is_file():
            print("skip (no clip yet):", h["id"]); continue
        t_in, t_out = float(h["in"]), float(h["out"])
        out = OUT / name(h)
        if "--hd" in force:
            (OUT / "hd" / name(h)).unlink(missing_ok=True)
        if h["id"] in force:   # a replaced source clip: cut its spans again (python3 tools/hero_spans.py <clip id>)
            for f in (out, OUT / "hd" / name(h)):
                f.unlink(missing_ok=True)
        fr = h.get("frames")
        if not out.is_file():
            cut_frames(src, out, fr, 21) if fr else cut(src, out, t_in, t_out, 21)
        master = ROOT / "assets" / "media" / "release" / "full" / f'prev-{h["id"]}-1440p.mp4'
        if master.is_file() and not (OUT / "hd" / name(h)).is_file():
            cut_frames(master, OUT / "hd" / name(h), fr, HD_CRF) if fr else cut(master, OUT / "hd" / name(h), t_in, t_out, HD_CRF)
        still = STILLS / (f'{h["id"]}@{t_in:g}.jpg' if t_in else f'{h["id"]}.jpg')
        if still.is_file():
            from PIL import Image  # noqa: PLC0415
            (STILLS / "lq").mkdir(exist_ok=True)
            im = Image.open(still).convert("RGB")
            im.resize((480, round(480 * im.height / im.width)), Image.LANCZOS).save(STILLS / "lq" / still.name, quality=72, progressive=True, optimize=True)


if __name__ == "__main__":
    import sys
    main(tuple(sys.argv[1:]))
