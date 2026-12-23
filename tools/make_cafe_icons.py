#!/usr/bin/env python3
"""망하면 또 오픈함 — PWA 아이콘(180/192/512)과 앱인토스 600x600 로고 생성.

에스프레소 월넛 배경 + 크림 원판 + 커피잔(하트 라떼아트) + 골드 김·받침 심볼.
글자·인물 없음, 투명 없음(RGB), 라운드 모서리 없음(전체 채움).
PIL만 사용, 마스터 1200px에서 그린 뒤 LANCZOS로 줄여 각 크기를 만든다.
"""
import math
import os
from PIL import Image, ImageDraw

S = 1200  # master size


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def stroke_path(d, pts, width, fill):
    """둥근 끝·둥근 꺾임으로 폴리라인을 그린다."""
    r = width / 2
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        d.line([(x0, y0), (x1, y1)], fill=fill, width=int(width))
    for x, y in pts:
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def heart_points(cx, cy, size, n=90):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * size / 32.0, cy - y * size / 32.0))
    return pts


def make_master():
    # 에스프레소 월넛 세로 그라데이션 배경 (전체 채움, 투명·라운드 없음)
    img = Image.new("RGB", (S, S))
    top = (74, 47, 30)      # #4a2f1e
    mid = (60, 38, 24)      # #3c2618
    bot = (36, 21, 12)      # #24150c
    px = img.load()
    for y in range(S):
        t = y / (S - 1)
        c = lerp(top, mid, t / 0.55) if t < 0.55 else lerp(mid, bot, (t - 0.55) / 0.45)
        for x in range(S):
            px[x, y] = c
    d = ImageDraw.Draw(img, "RGBA")

    # 나뭇결 느낌의 아주 옅은 세로 결
    for gx in range(0, S, 46):
        d.line([(gx, 0), (gx, S)], fill=(255, 255, 255, 6), width=3)
        d.line([(gx + 18, 0), (gx + 18, S)], fill=(0, 0, 0, 26), width=5)

    # 크림 원판
    cx, cy, R = 600, 600, 425
    d.ellipse([cx - R - 16, cy - R - 16, cx + R + 16, cy + R + 16], fill=(143, 106, 43, 255))  # 골드 테두리
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(255, 246, 230, 255))                    # 크림
    d.ellipse([cx - R + 18, cy - R + 18, cx + R - 18, cy + R - 18],
              outline=(212, 162, 76, 150), width=6)

    gold = (212, 162, 76, 255)
    gold_hi = (244, 212, 137, 255)
    wood = (74, 47, 30, 255)
    espresso = (96, 58, 36, 255)

    # 받침(소서) — 골드 타원
    d.ellipse([270, 792, 930, 896], fill=(143, 106, 43, 255))
    d.ellipse([290, 792, 910, 876], fill=(212, 162, 76, 255))
    d.ellipse([350, 806, 850, 856], fill=(244, 212, 137, 255))

    # 김 — 골드 물결 3줄
    for sx, phase, top_y in [(482, 1.0, 250), (600, -1.0, 214), (718, 1.0, 250)]:
        pts = []
        steps = 26
        for i in range(steps + 1):
            t = i / steps
            y = 404 - t * (404 - top_y)
            x = sx + 24 * math.sin(t * math.pi * 2.1 * phase + 0.4)
            pts.append((x, y))
        stroke_path(d, pts, 26, gold)
        # 밝은 하이라이트
        stroke_path(d, [(x - 4, y) for x, y in pts], 9, gold_hi)

    # 손잡이 (오른쪽) — 잔 몸 위에 그려도 이음새가 보이도록 먼저 외곽선만
    d.arc([716, 512, 916, 744], start=-72, end=72, fill=wood, width=30)

    # 컵 몸통
    d.rounded_rectangle([380, 430, 820, 826], radius=86, fill=(255, 250, 240, 255),
                        outline=wood, width=28)

    # 커피 윗면 (에스프레소 크레마) + 골드 림
    d.ellipse([420, 396, 780, 512], fill=espresso, outline=gold, width=14)
    d.ellipse([446, 408, 590, 446], fill=(146, 96, 60, 110))  # 크레마 하이라이트

    # 하트 라떼아트 (크림)
    hp = heart_points(600, 464, 104)
    d.polygon(hp, fill=(255, 246, 230, 255))

    # 잔 몸통 아랫부분 옅은 그늘
    d.arc([404, 720, 796, 812], start=20, end=160, fill=(214, 190, 154, 120), width=14)

    return img


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    master = make_master()
    targets = {
        os.path.join(root, "cafe", "icon-180.png"): 180,
        os.path.join(root, "cafe", "icon-192.png"): 192,
        os.path.join(root, "cafe", "icon-512.png"): 512,
        "/workspace/downloads/cafe-reincarnation-logo-600.png": 600,
    }
    for path, size in targets.items():
        os.makedirs(os.path.dirname(path), exist_ok=True)
        im = master.resize((size, size), Image.LANCZOS)
        im.save(path, "PNG", optimize=True)
        print(path, im.size, im.mode, os.path.getsize(path))


if __name__ == "__main__":
    main()
