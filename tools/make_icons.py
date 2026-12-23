#!/usr/bin/env python3
"""OB 나면 또 환생함 — PWA 아이콘(180/192/512)과 앱인토스 600x600 로고 생성.

골프 깃발 + 흰 공 + 노란 포인트 미니멀 심볼. PIL만 사용, 마스터 1200px에서
그린 뒤 LANCZOS로 줄여 각 크기를 만든다.
"""
import os
from PIL import Image, ImageDraw, ImageFilter

S = 1200  # master size


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def make_master():
    # 세로 그라데이션 딥 그린 배경
    img = Image.new("RGB", (S, S))
    top = (34, 108, 71)     # #226c47
    bot = (12, 52, 35)      # #0c3423
    px = img.load()
    for y in range(S):
        c = lerp(top, bot, y / (S - 1))
        for x in range(S):
            px[x, y] = c
    d = ImageDraw.Draw(img, "RGBA")

    # 페어웨이 언덕 (부드러운 밝은 그린 타원)
    d.ellipse([S * -0.10, S * 0.655, S * 1.10, S * 0.985], fill=(46, 128, 86, 255))
    d.ellipse([S * 0.02, S * 0.685, S * 0.98, S * 0.955], fill=(54, 141, 96, 255))

    # 노란 포인트 — 왼쪽 위 작은 해
    sun = (S * 0.235, S * 0.295, S * 0.043)
    d.ellipse([sun[0] - sun[2], sun[1] - sun[2], sun[0] + sun[2], sun[1] + sun[2]],
              fill=(240, 195, 78, 255))

    # 홀 (깃대 아래 어두운 타원)
    hx, hy, hrx, hry = S * 0.585, S * 0.712, S * 0.118, S * 0.032
    d.ellipse([hx - hrx, hy - hry, hx + hrx, hy + hry], fill=(6, 28, 18, 255))

    # 깃대 (아이보리 기둥)
    pole_x = S * 0.585
    pole_w = S * 0.024
    pole_top = S * 0.205
    pole_bot = S * 0.712
    d.rounded_rectangle([pole_x - pole_w / 2, pole_top, pole_x + pole_w / 2, pole_bot],
                        radius=pole_w / 2, fill=(244, 240, 227, 255))
    # 깃대 오른쪽 옅은 그림자
    d.rounded_rectangle([pole_x + pole_w * 0.12, pole_top + 12, pole_x + pole_w / 2, pole_bot],
                        radius=pole_w / 2, fill=(214, 210, 194, 120))

    # 노란 깃발 (오른쪽으로 펄럭이는 페넌트)
    fy = pole_top + S * 0.012
    flag = [
        (pole_x + pole_w * 0.25, fy),
        (S * 0.795, fy + S * 0.072),
        (S * 0.750, fy + S * 0.118),
        (S * 0.795, fy + S * 0.166),
        (pole_x + pole_w * 0.25, fy + S * 0.166),
    ]
    d.polygon(flag, fill=(240, 195, 78, 255))
    # 깃발 안쪽 밝은 하이라이트
    d.polygon([(pole_x + pole_w * 0.25, fy + S * 0.012),
               (S * 0.745, fy + S * 0.076),
               (pole_x + pole_w * 0.25, fy + S * 0.082)], fill=(250, 216, 122, 255))

    # 공 그림자
    bx, by, br = S * 0.345, S * 0.655, S * 0.090
    d.ellipse([bx - br * 1.05, by + br * 0.78, bx + br * 1.05, by + br * 1.10],
              fill=(10, 42, 28, 150))
    # 공 본체
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=(250, 253, 250, 255))
    d.ellipse([bx - br, by - br, bx + br, by + br],
              outline=(208, 222, 211, 255), width=max(2, int(S * 0.004)))
    # 공 하단 옅은 그늘
    shade = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse([bx - br * 0.84, by - br * 0.10, bx + br * 0.84, by + br * 1.02],
               fill=(198, 216, 203, 78))
    shade = shade.filter(ImageFilter.GaussianBlur(S * 0.022))
    img.paste(shade, (0, 0), shade)
    d = ImageDraw.Draw(img, "RGBA")
    # 공 딤플
    for dx, dy in [(-0.032, -0.020), (0.024, -0.032), (0.000, 0.028), (0.045, 0.018), (-0.045, 0.030)]:
        cx, cy, r = bx + dx * S, by + dy * S, S * 0.0085
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(206, 220, 209, 255))
    # 공 하이라이트
    hlx, hly, hlr = bx - br * 0.34, by - br * 0.40, br * 0.20
    d.ellipse([hlx - hlr, hly - hlr, hlx + hlr, hly + hlr], fill=(255, 255, 255, 255))
    return img


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    master = make_master()
    targets = {
        os.path.join(root, "golf", "icon-180.png"): 180,
        os.path.join(root, "golf", "icon-192.png"): 192,
        os.path.join(root, "golf", "icon-512.png"): 512,
        "/workspace/downloads/ob-golf-logo-600.png": 600,
    }
    for path, size in targets.items():
        os.makedirs(os.path.dirname(path), exist_ok=True)
        im = master.resize((size, size), Image.LANCZOS)
        im.save(path, "PNG", optimize=True)
        print(path, im.size, os.path.getsize(path))


if __name__ == "__main__":
    main()
