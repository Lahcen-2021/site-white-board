#!/usr/bin/env python3
"""Draws the 1200x630 share images (og:image) for each language.

    python tools/make_og.py

Writes src/og/og-en.png, og-fr.png and og-ar.png. build.py copies them to
dist/assets/og/. Run this again only when the headline or the look changes.

It renders a small HTML card with Google Chrome or Microsoft Edge in headless
mode, so the brand fonts and Arabic text come out right. No extra Python
package is needed.

The card shows one person's board (a mind map of sticky notes and arrows) and
nothing that suggests several people drawing at once: no second cursor, no
avatars, no share panel.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "og"

TEXT = {
    "en": dict(dir="ltr", brand="SiteWhiteboard", h1="Free online whiteboard.", h2="No sign-up.",
               sub="Draw, sticky notes, shapes, PNG export. Saved on your device.",
               notes=["Exam plan", "Read ch. 3", "Practice tests", "Mind map", "Revise"]),
    "fr": dict(dir="ltr", brand="SiteTableauBlanc", h1="Tableau blanc en ligne gratuit.", h2="Sans inscription.",
               sub="Dessin, post-it, formes, export PNG. Enregistré sur votre appareil.",
               notes=["Révisions", "Chapitre 3", "Exercices", "Carte mentale", "Réviser"]),
    "ar": dict(dir="rtl", brand="موقع اللوحة البيضاء", h1="سبورة بيضاء مجانية على الإنترنت.", h2="بدون تسجيل.",
               sub="رسم، أوراق لاصقة، أشكال، تصدير PNG. تُحفظ على جهازك.",
               notes=["خطة المراجعة", "الفصل 3", "تمارين", "خريطة ذهنية", "مراجعة"]),
}

PAGE = """<!doctype html><html lang="{lang}" dir="{dir}"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700&family=Readex+Pro:wght@400;600;700&family=Shantell+Sans:wght@600&display=block" rel="stylesheet">
<style>
*{{box-sizing:border-box;margin:0}}
html,body{{width:1200px;height:630px;overflow:hidden}}
body{{background:#1f5fd1;font-family:"Bricolage Grotesque","Readex Pro",sans-serif;color:#fff;display:flex;padding:56px 60px;gap:44px}}
:lang(ar) body,body:lang(ar){{font-family:"Readex Pro",sans-serif}}
.copy{{flex:0 0 520px;display:flex;flex-direction:column}}
.brand{{display:flex;align-items:center;gap:14px;font-size:30px;font-weight:700}}
.logo{{width:48px;height:48px;border-radius:11px;background:#fbfcfc;position:relative}}
.logo:before{{content:"";position:absolute;left:16px;top:8px;width:16px;height:32px;border-radius:4px;background:#1f5fd1}}
.logo:after{{content:"";position:absolute;left:16px;top:17px;width:16px;height:4px;background:#174aa3}}
h1{{font-size:{h1size}px;line-height:1.08;font-weight:700;margin-top:58px;letter-spacing:-.01em}}
h1 span{{display:block;color:#fde89a}}
p{{font-size:25px;line-height:1.4;margin-top:26px;color:#dbe6fb;font-weight:400}}
.url{{margin-top:auto;font-size:26px;font-weight:600;direction:ltr;text-align:{start}}}
.board{{flex:1;background:#fbfcfc;border-radius:22px;position:relative;
  background-image:radial-gradient(#c5ced3 1.4px,transparent 1.4px);background-size:26px 26px;
  box-shadow:0 18px 40px rgba(10,25,60,.35)}}
.n{{position:absolute;font-family:"Shantell Sans","Readex Pro",cursive;font-weight:600;color:#1b2327;
  font-size:21px;padding:14px 16px;border-radius:6px;box-shadow:0 3px 8px rgba(20,30,36,.2);width:150px;text-align:center;line-height:1.2}}
:lang(ar) .n{{font-family:"Readex Pro",sans-serif}}
.c{{left:185px;top:205px;background:#fde89a;width:180px;font-size:24px;transform:rotate(-2deg)}}
.a{{left:30px;top:40px;background:#cfe0fb;transform:rotate(-4deg)}}
.b{{left:372px;top:36px;background:#cdeed9;transform:rotate(3deg)}}
.d{{left:28px;top:390px;background:#fbd3cf;transform:rotate(2deg)}}
.e{{left:372px;top:392px;background:#e3d4f8;transform:rotate(-3deg)}}
svg{{position:absolute;inset:0;width:100%;height:100%}}
</style></head><body>
<div class="copy">
  <div class="brand"><i class="logo"></i>{brand}</div>
  <h1>{h1}<span>{h2}</span></h1>
  <p>{sub}</p>
  <div class="url">www.sitewhiteboard.com</div>
</div>
<div class="board">
  <svg viewBox="0 0 516 518" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="5">
    <path d="M222 203 Q170 160 134 106" stroke="#1f5fd1"/><path d="M128 124 L134 106 L152 112" stroke="#1f5fd1"/>
    <path d="M330 203 Q380 160 414 102" stroke="#1f8a4c"/><path d="M396 108 L414 102 L418 121" stroke="#1f8a4c"/>
    <path d="M222 262 Q170 320 134 384" stroke="#d8342c"/><path d="M130 365 L134 384 L153 378" stroke="#d8342c"/>
    <path d="M330 262 Q380 320 414 386" stroke="#7a45c9"/><path d="M396 380 L414 386 L417 366" stroke="#7a45c9"/>
  </svg>
  <div class="n c">{n0}</div><div class="n a">{n1}</div><div class="n b">{n2}</div><div class="n d">{n3}</div><div class="n e">{n4}</div>
</div>
</body></html>"""


def browser():
    # Chrome first: Edge on Windows often hands the job to an Edge window already open and writes nothing.
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              "/usr/bin/google-chrome", "/usr/bin/chromium", "/opt/pw-browsers/chromium"):
        if Path(p).exists():
            return p
    for name in ("google-chrome", "chromium", "chrome", "msedge"):
        if shutil.which(name):
            return shutil.which(name)
    sys.exit("No Edge or Chrome found to draw the images.")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    exe = browser()
    with tempfile.TemporaryDirectory() as tmp:
        for lang, t in TEXT.items():
            page = Path(tmp) / f"og-{lang}.html"
            page.write_text(PAGE.format(lang=lang, dir=t["dir"], brand=t["brand"], h1=t["h1"], h2=t["h2"], sub=t["sub"],
                                        start="right" if t["dir"] == "rtl" else "left",
                                        h1size={"en": 58, "fr": 54, "ar": 50}[lang],
                                        **{f"n{i}": n for i, n in enumerate(t["notes"])}), encoding="utf8")
            out = OUT / f"og-{lang}.png"
            subprocess.run([exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                            "--window-size=1200,630", "--virtual-time-budget=6000", f"--user-data-dir={tmp}/profile",
                            f"--screenshot={out}", page.as_uri()], check=True, capture_output=True, timeout=90)
            print("wrote", out, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
