#!/usr/bin/env python3
"""Render claude-wrapped-<year>.html to a 1080x1920 MP4 (with the chiptune) for Reels/TikTok/Shorts.

Needs: pip install playwright && python -m playwright install chromium, plus ffmpeg on PATH.
No Playwright? Open the HTML in Chrome instead and press R (records in real time).

  python3 render.py claude-wrapped-2026/claude-wrapped-2026.html
  python3 render.py page.html --reel --out reel.mp4        # ~80s cut for Reels
"""
import argparse, asyncio, base64, os, shutil, subprocess, sys, tempfile


async def run(a):
    from playwright.async_api import async_playwright
    html = os.path.abspath(a.html)
    q = "?render=1" + ("&slides=" + a.slides if a.slides else "") + ("&nobars=1" if a.no_bars else "")
    tmp = tempfile.mkdtemp(prefix="cw-")
    async with async_playwright() as p:
        kw = {"args": ["--autoplay-policy=no-user-gesture-required"]}
        if a.chrome:
            kw["executable_path"] = a.chrome
        b = await p.chromium.launch(**kw)
        pg = await b.new_page(viewport={"width": 540, "height": 960})
        await pg.goto("file://" + html + q)
        total = await pg.evaluate("CW.total")
        n = int(total * a.fps)
        print("rendering %d frames (%.1fs)..." % (n, total))
        for i in range(n):
            url = await pg.evaluate("t => CW.small(t)", i / a.fps)
            open(os.path.join(tmp, "f%05d.png" % i), "wb").write(base64.b64decode(url.split(",", 1)[1]))
            if i % (a.fps * 10) == 0:
                print("  %3d%%" % (100 * i // n))
        wav = os.path.join(tmp, "a.wav")
        if not a.mute:
            open(wav, "wb").write(base64.b64decode(await pg.evaluate("CW.wav(44100)")))
        await b.close()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", os.path.join(tmp, "f%05d.png")]
    if not a.mute:
        cmd += ["-i", wav]
    cmd += ["-vf", "scale=2160:3840:flags=neighbor,scale=1080:1920:flags=area", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(a.crf), "-pix_fmt", "yuv420p"]
    if not a.mute:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print("wrote", a.out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--out", default=None)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--slides", default="", help="comma list of slide ids (default: all)")
    ap.add_argument("--reel", action="store_true", help="~80s cut: cover, number, status, age, catchphrase, claudesaid, receipt, tokens, twin, connected, outro")
    ap.add_argument("--no-bars", action="store_true", help="hide the story progress bars")
    ap.add_argument("--mute", action="store_true")
    ap.add_argument("--crf", type=int, default=18, help="x264 quality (lower = bigger, sharper)")
    ap.add_argument("--chrome", default=None, help="path to a Chrome/Chromium binary")
    a = ap.parse_args()
    if a.reel and not a.slides:
        a.slides = "cover,number,status,age,catchphrase,claudesaid,receipt,tokens,twin,connected,outro"
    a.out = a.out or os.path.splitext(a.html)[0] + ".mp4"
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found. Open the HTML in Chrome and press R instead.")
    asyncio.run(run(a))


if __name__ == "__main__":
    main()
