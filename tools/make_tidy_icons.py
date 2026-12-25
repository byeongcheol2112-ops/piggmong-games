#!/usr/bin/env python3
"""딱 맞게 정리해! v2 — PWA 아이콘(180/192/512) 생성.

tidy/index.html 의 실제 v2 미니어처 아트(pieceSvg)와 스테이지 1의 완성 배치를 그대로 빌려와
512×512 월넛 수납 트레이 아이콘을 Playwright 로 렌더하고, PIL LANCZOS 로 192·180 을 줄인다.
외부 에셋 없음(전부 코드로 그린 벡터).
"""
import os
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # work/piggmong-games
OUT = os.path.join(ROOT, "tidy")
CHROME = "/workspace/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome"
ARGS = ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]
LD = "/workspace/tmp/golflibs/root/usr/lib/x86_64-linux-gnu:/workspace/.lo/sysroot/usr/lib/x86_64-linux-gnu:/workspace/.lo/root/usr/lib/x86_64-linux-gnu:/workspace/tmp/chromelibs/usr/lib/x86_64-linux-gnu"
os.environ["LD_LIBRARY_PATH"] = LD

BUILD_JS = r"""
() => {
  const T = window.__T; const st = T.STAGES[0]; const FRAME = 26; const g = 87;
  const inner = st.W * g, bsz = inner + FRAME * 2;          // 400
  const off = Math.round((512 - bsz) / 2);                   // 56
  const root = document.createElement('div');
  root.style.cssText = 'position:fixed;left:0;top:0;width:512px;height:512px;overflow:hidden;z-index:99999;'
    + 'background:radial-gradient(120% 90% at 46% 30%, #fbf5ea 0%, #efe3d0 55%, #d9c4a6 100%)';
  const grain = document.createElement('div');
  grain.style.cssText = "position:absolute;inset:0;opacity:.5;mix-blend-mode:multiply;background-image:url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 .25 0 0 0 0 .17 0 0 0 0 .1 0 0 0 .5 0'/%3E%3C/filter%3E%3Crect width='160' height='160' filter='url(%23n)'/%3E%3C/svg%3E\");";
  root.appendChild(grain);
  const board = document.createElement('div');
  board.style.cssText = 'position:absolute;left:' + off + 'px;top:' + off + 'px;width:' + bsz + 'px;height:' + bsz + 'px;border-radius:44px;'
    + 'background:linear-gradient(158deg,#7a563c 0%,#5d3f2c 42%,#4a3122 100%);'
    + 'box-shadow:0 1px 0 rgba(255,235,205,.3) inset,0 -6px 0 rgba(24,14,8,.4) inset,0 22px 34px -14px rgba(30,18,8,.55);';
  root.appendChild(board);
  const ti = document.createElement('div');
  ti.style.cssText = 'position:absolute;left:' + FRAME + 'px;top:' + FRAME + 'px;width:' + inner + 'px;height:' + inner + 'px;border-radius:22px;overflow:hidden;'
    + 'background:linear-gradient(160deg,#d6ae7c 0%,#c59763 55%,#b3854f 100%);box-shadow:inset 0 8px 16px rgba(40,24,10,.55), inset 0 0 0 2px rgba(60,38,20,.55);';
  board.appendChild(ti);
  for (let r = 0; r < st.H; r++) for (let c = 0; c < st.W; c++) {
    const cell = document.createElement('div');
    cell.style.cssText = 'position:absolute;border-radius:9px;left:' + (c * g + 5) + 'px;top:' + (r * g + 5) + 'px;width:' + (g - 10) + 'px;height:' + (g - 10) + 'px;'
      + 'background:linear-gradient(180deg,rgba(255,240,215,.14),rgba(70,45,22,.10));box-shadow:inset 0 3px 5px rgba(50,30,15,.38), inset 0 -1px 0 rgba(255,235,205,.22), 0 0 0 2px rgba(70,45,22,.16);';
    ti.appendChild(cell);
  }
  (st.sol || []).forEach(function(s){
    const shape = T.KINDS[s.k].shape;
    const base = T.SHAPES[shape]; let w0 = 0, h0 = 0;
    base.forEach(function(x){ w0 = Math.max(w0, x[1] + 1); h0 = Math.max(h0, x[0] + 1); });
    // shapeOri 와 같은 회전 계산(여기서는 T.pieceSvg 가 rot0 기준이므로 회전 후 크기만 필요)
    function norm(cs){ let mr = 9, mc = 9; cs.forEach(function(x){ mr = Math.min(mr, x[0]); mc = Math.min(mc, x[1]); }); return cs.map(function(x){ return [x[0]-mr, x[1]-mc]; }); }
    let oc = norm(base.map(function(x){ return x.slice(); }));
    for (let i = 0; i < (s.rot % 4); i++) oc = norm(oc.map(function(x){ return [x[1], -x[0]]; }));
    let ow = 0, oh = 0; oc.forEach(function(x){ ow = Math.max(ow, x[1] + 1); oh = Math.max(oh, x[0] + 1); });
    const cx = FRAME + (s.c + ow / 2) * g, cy = FRAME + (s.r + oh / 2) * g;
    const el = document.createElement('div');
    el.style.cssText = 'position:absolute;transform-origin:50% 50%;left:' + (cx - w0 * g / 2) + 'px;top:' + (cy - h0 * g / 2) + 'px;width:' + (w0 * g) + 'px;height:' + (h0 * g) + 'px;'
      + 'transform:rotate(' + (s.rot * 90) + 'deg);filter:drop-shadow(0 7px 6px rgba(20,12,6,.42));';
    el.innerHTML = T.pieceSvg(s.k);
    const svg = el.querySelector('svg'); svg.style.width = '100%'; svg.style.height = '100%'; svg.style.display = 'block';
    board.appendChild(el);
  });
  // 상단 하이라이트 라인
  const shine = document.createElement('div');
  shine.style.cssText = 'position:absolute;inset:0;border-radius:44px;box-shadow:inset 0 0 0 1.5px rgba(255,225,190,.22);pointer-events:none';
  board.appendChild(shine);
  document.body.appendChild(root);
  return true;
}
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    url = "file://" + os.path.join(OUT, "index.html")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=ARGS, timeout=30000)
        ctx = b.new_context(viewport={"width": 512, "height": 512}, device_scale_factor=1)
        pg = ctx.new_page()
        pg.goto(url, wait_until="load")
        pg.wait_for_timeout(500)
        pg.evaluate(BUILD_JS)
        pg.wait_for_timeout(200)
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
        pt = os.path.join(OUT, name)
        print(name, Image.open(pt).size, f"{os.path.getsize(pt) / 1024:.0f}KB")


if __name__ == "__main__":
    main()
