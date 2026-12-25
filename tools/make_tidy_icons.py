#!/usr/bin/env python3
"""딱 맞게 정리해! — PWA 아이콘(180/192/512) 생성.

512×512 SVG 아이콘을 브라우저(Playwright/Chromium)로 렌더해 icon-512.png를 만들고
PIL LANCZOS로 192·180을 줄인다. 외부 에셋 없음(전부 코드로 그린 벡터).
"""
import os

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # work/piggmong-games
OUT = os.path.join(ROOT, "tidy")
CHROME = "/workspace/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome"
ARGS = ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]
LD = "/workspace/tmp/golflibs/root/usr/lib/x86_64-linux-gnu:/workspace/.lo/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.lo/root/usr/lib/x86_64-linux-gnu:/workspace/tmp/chromelibs/usr/lib/x86_64-linux-gnu"
os.environ["LD_LIBRARY_PATH"] = LD

ICON_SVG = r'''
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#4bd6b5"/>
      <stop offset="0.55" stop-color="#23a085"/>
      <stop offset="1" stop-color="#14705e"/>
    </linearGradient>
    <radialGradient id="glow" cx="50%" cy="30%" r="70%">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.35"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="512" height="512" fill="url(#bg)"/>
  <rect width="512" height="512" fill="url(#glow)"/>
  <circle cx="256" cy="266" r="206" fill="#e9fbf5" opacity="0.95"/>
  <!-- 선반 -->
  <rect x="58" y="322" width="396" height="34" rx="17" fill="#d9a46b"/>
  <rect x="58" y="322" width="396" height="12" rx="6" fill="#efc392"/>
  <ellipse cx="256" cy="398" rx="170" ry="16" fill="#0d5c4c" opacity="0.25"/>
  <!-- 왼쪽 수납함 (펜) -->
  <rect x="72" y="214" width="122" height="112" rx="26" fill="#ffe2b0" stroke="#b9824d" stroke-width="10"/>
  <rect x="90" y="262" width="86" height="10" rx="5" fill="#b9824d" opacity="0.35"/>
  <g transform="translate(96 168) rotate(-8 36 36)">
    <rect x="24" y="2" width="22" height="16" rx="5" fill="#2f6bd8"/>
    <rect x="24" y="14" width="22" height="48" rx="3" fill="#5b97f5" stroke="#2f6bd8" stroke-width="4"/>
    <path d="M24 62h22l-11 20z" fill="#4b3524"/>
  </g>
  <g transform="translate(148 176) rotate(10 30 30)">
    <rect x="18" y="0" width="22" height="14" rx="5" fill="#ff8fa3"/>
    <rect x="18" y="12" width="22" height="6" fill="#c9d3dd"/>
    <rect x="18" y="16" width="22" height="44" fill="#ffc93c" stroke="#e0a51e" stroke-width="4"/>
    <path d="M18 60h22l-11 20z" fill="#e8c08f"/>
    <path d="M24 70h10l-5 8z" fill="#4b3524"/>
  </g>
  <!-- 가운데 수납함 (양말) -->
  <rect x="200" y="228" width="118" height="98" rx="24" fill="#a9ecdf" stroke="#1f8d77" stroke-width="10"/>
  <g transform="translate(222 156) rotate(4 40 40)">
    <path d="M18 8h34v46c0 5 4 9 9 11l17 8c9 4 9 17 0 21-6 3-13 2-19-1l-27-14c-7-4-12-11-12-19V8z" fill="#ff6b6b" stroke="#d64545" stroke-width="5" stroke-linejoin="round"/>
    <rect x="18" y="8" width="34" height="15" fill="#fff3e2" stroke="#d64545" stroke-width="5"/>
  </g>
  <!-- 오른쪽 바구니 (사과) -->
  <rect x="328" y="240" width="112" height="86" rx="24" fill="#ffd9a8" stroke="#b9824d" stroke-width="10"/>
  <g transform="translate(350 166)">
    <path d="M42 18c-9-7-30-9-37 9-7 21 7 48 23 50 7 1 9-2 14-2s7 3 14 2c16-2 30-29 23-50-7-18-28-16-37-9z" fill="#ff5d5d" stroke="#d33b3b" stroke-width="5"/>
    <path d="M42 18c0-9 3-16 10-21" fill="none" stroke="#7a5233" stroke-width="6" stroke-linecap="round"/>
    <path d="M49 6c7-7 16-5 19 2-7 5-14 5-19-2z" fill="#5bb85f"/>
  </g>
  <!-- 체크 배지 -->
  <circle cx="384" cy="120" r="80" fill="#ffc94d" stroke="#fff8e6" stroke-width="14"/>
  <path d="M344 122l28 28 52-60" fill="none" stroke="#14705e" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>
  <!-- 반짝이 -->
  <path d="M120 96l10 26 26 10-26 10-10 26-10-26-26-10 26-10z" fill="#fff8e6"/>
  <path d="M206 66l7 17 17 7-17 7-7 17-7-17-17-7 17-7z" fill="#fff8e6" opacity="0.9"/>
  <circle cx="74" cy="176" r="11" fill="#ffc94d"/>
  <circle cx="452" cy="252" r="9" fill="#fff8e6" opacity="0.9"/>
</svg>
'''

HTML = "<!doctype html><html><head><meta charset='utf-8'><style>html,body{margin:0;padding:0;background:#23a085}svg{display:block}</style></head><body>" + ICON_SVG + "</body></html>"


def main():
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
        ctx = b.new_context(viewport={"width": 512, "height": 512}, device_scale_factor=1)
        pg = ctx.new_page()
        pg.set_content(HTML, wait_until="load")
        pg.wait_for_timeout(150)
        path512 = os.path.join(OUT, "icon-512.png")
        pg.screenshot(path=path512, clip={"x": 0, "y": 0, "width": 512, "height": 512})
        ctx.close()
        b.close()
    im = Image.open(path512).convert("RGB")
    assert im.size == (512, 512), im.size
    im.save(path512, "PNG", optimize=True)
    for s in (192, 180):
        im.resize((s, s), Image.LANCZOS).save(os.path.join(OUT, f"icon-{s}.png"), "PNG", optimize=True)
    for name in ("icon-512.png", "icon-192.png", "icon-180.png"):
        p_ = os.path.join(OUT, name)
        print(name, Image.open(p_).size, f"{os.path.getsize(p_)/1024:.0f}KB")


if __name__ == "__main__":
    main()
