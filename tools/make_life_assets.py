#!/usr/bin/env python3
"""「인생 2회차」 아트 에셋 일괄 변환·압축.

원본:  work/life-art-src/raw_*.png (장면 15컷, 1344x756) · work/life-portrait-src/{m,f}/*.png (초상 16x2컷, 1024x1024)
출력:  work/piggmong-games/life/assets/scene_<key>.jpg (960x540) · portraits_m/<slot>.jpg · portraits_f/<slot>.jpg (480x480)
- raw_fall 은 인화지 여백 테두리를 안쪽으로 크롭하고 톤을 살짝 올려 다른 컷과 톤을 맞춘다.
- 장면은 폭 960, 초상은 480 정사각형으로 압축해 번들 목표(장면 ~1.0MB + 초상 <=0.7MB) 안에 넣는다.
"""
import os, sys
from PIL import Image, ImageEnhance, ImageOps

WS = "/workspace"
SRC_SCENE = os.path.join(WS, "work/life-art-src")
SRC_PORT = os.path.join(WS, "work/life-portrait-src")
OUT = os.path.join(WS, "work/piggmong-games/life/assets")

SCENES = ["birth", "child", "teen", "youth", "work", "love", "fall", "president",
          "doctor", "law", "police", "star", "senior", "cover", "free"]
SLOTS = ["01-baby", "02-child", "03-teen", "04-exam", "05-college", "06-goshiwon", "07-rookie",
         "08-doctor", "09-police", "10-lawyer", "11-star", "12-ceo", "13-fall", "14-president",
         "15-senior", "16-elder"]


def scene(src, key):
    im = Image.open(os.path.join(SRC_SCENE, f"raw_{key}.png")).convert("RGB")
    w, h = im.size
    if key == "fall":
        # 인화지 테두리(밝은 여백 + 어두운 액자 비네팅)를 안쪽으로 잘라낸다
        inset = 32
        im = im.crop((inset, inset, w - inset, h - inset))
        tw, th = im.size
        nw = int(th * 16 / 9)
        dx = (tw - nw) // 2
        im = im.crop((dx, 0, dx + nw, th))
        # 톤 보정: 너무 어두워 다른 컷과 밝기 차가 크므로 살짝 올리고 콘트라스트 완화
        im = ImageEnhance.Brightness(im).enhance(1.18)
        im = ImageEnhance.Contrast(im).enhance(0.94)
        im = ImageEnhance.Color(im).enhance(1.05)
    out = im.resize((960, 540), Image.LANCZOS)
    dst = os.path.join(OUT, f"scene_{key}.jpg")
    q = 76
    while q >= 62:
        out.save(dst, "JPEG", quality=q, optimize=True, progressive=True)
        if os.path.getsize(dst) <= 90_000:
            break
        q -= 3
    return dst, os.path.getsize(dst)


def portrait(src, gender, slot):
    im = Image.open(os.path.join(SRC_PORT, gender, slot + ".png")).convert("RGB")
    w, h = im.size
    # 정면 버스트 구도를 유지한 채 정사각형으로 중앙 크롭
    s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
    out = im.resize((440, 440), Image.LANCZOS)
    d = os.path.join(OUT, "portraits_m" if gender == "m" else "portraits_f")
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, slot + ".jpg")
    # 480px 원본 → 목표 22KB 이하가 되도록 품질을 자동 조정
    q = 82
    while q >= 55:
        out.save(dst, "JPEG", quality=q, optimize=True, progressive=True)
        if os.path.getsize(dst) <= 20_000:
            break
        q -= 4
    return dst, os.path.getsize(dst)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    total = 0
    print("── 장면 15컷 ──")
    for k in SCENES:
        dst, sz = scene(SRC_SCENE, k)
        total += sz
        print(f"  scene_{k}.jpg  {sz/1024:5.1f} KB")
    print("── 초상 남 16컷 ──")
    for s in SLOTS:
        dst, sz = portrait(SRC_PORT, "m", s)
        total += sz
        print(f"  m/{s}.jpg  {sz/1024:5.1f} KB")
    print("── 초상 여 16컷 ──")
    for s in SLOTS:
        dst, sz = portrait(SRC_PORT, "f", s)
        total += sz
        print(f"  f/{s}.jpg  {sz/1024:5.1f} KB")
    print(f"TOTAL {total/1024:.1f} KB")
