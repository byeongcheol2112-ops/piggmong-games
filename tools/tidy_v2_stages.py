#!/usr/bin/env python3
"""딱 맞게 정리해! v2 — 스테이지(폴리오미노 패킹 퍼즐) 정의 · 솔버 · 데이터 생성.

- 물건 종류(KINDS)는 모양(polyomino)과 한국어/영어 이름을 갖는다.
- 스테이지(STAGES)는 격자 H×W · 장애물 칸(blocked) · 물건 목록을 갖는다.
- 정확 덮기(exact cover) 백트래킹 솔버로 (a) 해답 존재 여부, (b) 서로 다른 타일링 개수(상한 포함),
  (c) 해답 하나(힌트용)를 구한다.
- 결과는 tools/tidy_v2_data.json 으로 저장하고, build 단계에서 tidy/index.html 의
  /*__TIDY_V2_DATA_BEGIN__*/ ~ /*__TIDY_V2_DATA_END__*/ 사이에 JS 리터럴로 주입한다.

사용:
  python3 tools/tidy_v2_stages.py verify     # 현재 스테이지 검증(해답·개수·힌트해 존재)
  python3 tools/tidy_v2_stages.py build      # data.json → tidy/index.html 주입
  python3 tools/tidy_v2_stages.py search     # 스테이지 무작위 탐색(개발용)
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA_JSON = os.path.join(HERE, "tidy_v2_data.json")
HTML = os.path.join(ROOT, "tidy/index.html")
MARK_BEGIN = "/*__TIDY_V2_DATA_BEGIN__*/"
MARK_END = "/*__TIDY_V2_DATA_END__*/"

# ─────────────────────────── 도형(polyomino) ───────────────────────────
SHAPES = {
    "I1": [[0, 0]],
    "I2": [[0, 0], [0, 1]],
    "I3": [[0, 0], [0, 1], [0, 2]],
    "I4": [[0, 0], [0, 1], [0, 2], [0, 3]],
    "O": [[0, 0], [0, 1], [1, 0], [1, 1]],
    "R23": [[0, 0], [0, 1], [0, 2], [1, 0], [1, 1], [1, 2]],
    "L3": [[0, 0], [1, 0], [1, 1]],
    "L4": [[0, 0], [1, 0], [2, 0], [2, 1]],
    "T4": [[0, 0], [0, 1], [0, 2], [1, 1]],
    "S4": [[0, 1], [0, 2], [1, 0], [1, 1]],
    "P5": [[0, 0], [0, 1], [1, 0], [1, 1], [2, 0]],
    "U5": [[0, 0], [0, 2], [1, 0], [1, 1], [1, 2]],
}


def norm(cells):
    mr = min(r for r, c in cells)
    mc = min(c for r, c in cells)
    return tuple(sorted((r - mr, c - mc) for r, c in cells))


def rot90(cells):
    """시계 방향 90°: (r,c) -> (c, -r)."""
    return norm([(c, -r) for r, c in cells])


def orientations(shape):
    out = []
    cur = norm(SHAPES[shape])
    for _ in range(4):
        if cur not in out:
            out.append(cur)
        cur = rot90(cur)
    return out


ORIENTS = {k: orientations(k) for k in SHAPES}
SHAPE_AREA = {k: len(v) for k, v in SHAPES.items()}

# ─────────────────────────── 물건 종류(KINDS) ───────────────────────────
# kind -> (shape, ko, en)
KINDS = {
    # I1 (1칸)
    "mug": ("I1", "머그컵", "Mug"),
    "perfume": ("I1", "향수병", "Perfume"),
    "candle": ("I1", "향초", "Candle"),
    "lipstick": ("I1", "립스틱", "Lipstick"),
    "succulent": ("I1", "다육 화분", "Succulent"),
    "tape": ("I1", "테이프", "Tape"),
    "oil": ("I1", "오일병", "Oil bottle"),
    "lens": ("I1", "카메라 렌즈", "Camera lens"),
    # I2 (1×2)
    "diary": ("I2", "다이어리", "Diary"),
    "passport": ("I2", "여권", "Passport"),
    "wallet": ("I2", "지갑", "Wallet"),
    "tumbler": ("I2", "텀블러", "Tumbler"),
    "glasses": ("I2", "안경집", "Glasses case"),
    "brush": ("I2", "화장 브러시", "Makeup brush"),
    "wine": ("I2", "와인병", "Wine bottle"),
    "phone": ("I2", "스마트폰", "Phone"),
    "chocolate": ("I2", "초콜릿", "Chocolate"),
    "remote": ("I2", "리모컨", "Remote"),
    "handmirror": ("I2", "손거울", "Hand mirror"),
    # I3 (1×3)
    "book": ("I3", "책", "Book"),
    "keyboard": ("I3", "미니 키보드", "Keyboard"),
    "screwdriver": ("I3", "드라이버 세트", "Screwdriver set"),
    "ruler": ("I3", "자", "Ruler"),
    "umbrella_fold": ("I3", "접이식 우산", "Foldable umbrella"),
    # I4 (1×4)
    "umbrella": ("I4", "장우산", "Umbrella"),
    "mat": ("I4", "롤 매트", "Rolled mat"),
    # O (2×2)
    "laptop": ("O", "노트북", "Laptop"),
    "camera": ("O", "카메라", "Camera"),
    "pot": ("O", "냄비", "Pot"),
    "lunchbox": ("O", "도시락 찬합", "Lunchbox"),
    "knit": ("O", "접은 니트", "Folded knit"),
    "plant": ("O", "화분", "Plant"),
    "book_open": ("O", "펼친 책", "Open book"),
    "tablet": ("O", "태블릿", "Tablet"),
    "toaster": ("O", "토스터", "Toaster"),
    # R23 (2×3)
    "blanket": ("R23", "접은 담요", "Folded blanket"),
    "sketchbook": ("R23", "펼친 스케치북", "Sketchbook"),
    "cuttingboard": ("R23", "도마", "Cutting board"),
    "pillow": ("R23", "베개", "Pillow"),
    # L3
    "lamp": ("L3", "데스크 램프", "Desk lamp"),
    "dryer": ("L3", "헤어 드라이어", "Hair dryer"),
    "charger": ("L3", "충전 거치대", "Charging stand"),
    # L4
    "wrench": ("L4", "렌치", "Wrench"),
    "scarf": ("L4", "스카프", "Scarf"),
    "towel": ("L4", "수건", "Towel"),
    # T4
    "tshirt": ("T4", "접은 티셔츠", "Folded T-shirt"),
    # S4
    "cable": ("S4", "정리한 케이블", "Cable"),
    # P5
    "kettle": ("P5", "주전자", "Kettle"),
    "iron": ("P5", "다리미", "Iron"),
    # U5
    "headphones": ("U5", "헤드폰", "Headphones"),
}

# ─────────────────────────── 스테이지 정의 ───────────────────────────
# blocked: [row, col] 목록. pieces: kind 목록(같은 스테이지에서 중복 없음).
# sol: 솔버가 채운다 {k, r, c, rot} — rot: 0..3 (시계 방향 90°×rot), r/c = 회전 후 바운딩박스 좌상단.
STAGES = [
    {"no": 1, "key": "desk", "ko": "책상 첫 칸", "en": "First Drawer", "H": 4, "W": 4, "blocked": [],
     "pieces": ["laptop", "camera", "book", "diary", "ruler"]},
    {"no": 2, "key": "vanity", "ko": "화장대 정리", "en": "Vanity Drawer", "H": 4, "W": 4, "blocked": [[1, 2]],
     "pieces": ["brush", "dryer", "glasses", "lamp", "perfume", "tablet"]},
    {"no": 3, "key": "kitchen", "ko": "주방 찬장", "en": "Kitchen Cupboard", "H": 4, "W": 5, "blocked": [[0, 0]],
     "pieces": ["book_open", "candle", "kettle", "oil", "pot", "tumbler", "wine"]},
    {"no": 4, "key": "wardrobe", "ko": "옷장 서랍", "en": "Wardrobe Drawer", "H": 4, "W": 5, "blocked": [[1, 4], [2, 4]],
     "pieces": ["blanket", "diary", "glasses", "perfume", "scarf", "tape", "wallet"]},
    {"no": 5, "key": "carryon", "ko": "여행 캐리어", "en": "Carry-on Case", "H": 5, "W": 5, "blocked": [[2, 2]],
     "pieces": ["blanket", "camera", "chocolate", "knit", "perfume", "phone", "umbrella_fold", "wallet"]},
    {"no": 6, "key": "utility", "ko": "다용도 선반", "en": "Utility Shelf", "H": 5, "W": 5, "blocked": [[0, 0], [4, 4]],
     "pieces": ["iron", "lamp", "lens", "mat", "ruler", "screwdriver", "tape", "umbrella_fold"]},
    {"no": 7, "key": "study", "ko": "서재 책상", "en": "Study Desk", "H": 5, "W": 6, "blocked": [[0, 5]],
     "pieces": ["book", "book_open", "camera", "diary", "glasses", "lamp", "laptop", "mug", "phone", "plant"]},
    {"no": 8, "key": "bath", "ko": "욕실 선반", "en": "Bathroom Shelf", "H": 5, "W": 6, "blocked": [[4, 0], [4, 5]],
     "pieces": ["cable", "charger", "dryer", "glasses", "perfume", "plant", "scarf", "succulent", "towel", "tumbler"]},
    {"no": 9, "key": "camp", "ko": "캠핑 박스", "en": "Camping Box", "H": 5, "W": 6, "blocked": [[0, 0], [2, 2], [4, 5]],
     "pieces": ["camera", "candle", "chocolate", "lamp", "mug", "pillow", "succulent", "towel", "umbrella_fold", "wine"]},
    {"no": 10, "key": "artist", "ko": "아티스트 데스크", "en": "Artist Desk", "H": 6, "W": 6, "blocked": [[0, 5], [5, 0]],
     "pieces": ["blanket", "brush", "cable", "candle", "keyboard", "knit", "lamp", "phone", "sketchbook", "tape", "wallet"]},
    {"no": 11, "key": "office", "ko": "홈 오피스", "en": "Home Office", "H": 6, "W": 6, "blocked": [[0, 0], [3, 3], [5, 5]],
     "pieces": ["book_open", "charger", "glasses", "headphones", "phone", "tablet", "tape", "towel", "tshirt", "tumbler", "wallet"]},
    {"no": 12, "key": "move", "ko": "이사 가는 날", "en": "Moving Day", "H": 6, "W": 6, "blocked": [[1, 1], [1, 4], [4, 1], [4, 4]],
     "pieces": ["book", "cable", "chocolate", "knit", "lamp", "perfume", "plant", "ruler", "screwdriver", "succulent", "towel"]},
]


def shape_of(kind):
    return KINDS[kind][0]


def piece_placements(height, width, blocked, shape):
    """(shape)의 모든 (rot, r, c, mask) — 회전 후 바운딩박스가 격자/장애물을 벗어나지 않는 것."""
    blocked_set = set(map(tuple, blocked))
    out = []
    for rot in range(4):
        cells = ORIENTS[shape][rot % len(ORIENTS[shape])] if False else None
    # 회전별로 실제 회전 결과를 다시 계산(오리엔트 순서와 rot 번호를 일치시킨다)
    cur = norm(SHAPES[shape])
    seen = {}
    for rot in range(4):
        if cur not in seen:
            seen[cur] = rot
        cur = rot90(cur)
    ori_list = list(seen.items())  # (cells, first rot)
    for cells, rot in ori_list:
        h = max(r for r, c in cells) + 1
        w = max(c for r, c in cells) + 1
        for r in range(height - h + 1):
            for c in range(width - w + 1):
                ok = True
                mask = 0
                for dr, dc in cells:
                    rr, cc = r + dr, c + dc
                    if (rr, cc) in blocked_set:
                        ok = False
                        break
                    mask |= 1 << (rr * width + cc)
                if ok:
                    out.append({"rot": rot, "r": r, "c": c, "w": w, "h": h, "mask": mask})
    return out


def solve_stage(stage, limit=2000, nodes_cap=3_000_000):
    """정확 덮기: 해답 개수(상한까지)와 첫 해답 하나를 반환."""
    H, W = stage["H"], stage["W"]
    blocked = set(map(tuple, stage["blocked"]))
    full = 0
    for r in range(H):
        for c in range(W):
            if (r, c) not in blocked:
                full |= 1 << (r * W + c)
    kinds = list(stage["pieces"])
    shapes = [shape_of(k) for k in kinds]
    pls = [piece_placements(H, W, stage["blocked"], s) for s in shapes]
    # 같은 모양 조각은 순서를 가지지 않는다(중복 타일링 방지): shape별 index 그룹
    n = len(kinds)
    # 각 칸을 덮는 (pieceIdx, placementIdx) 목록
    cover = [[] for _ in range(H * W)]
    for i in range(n):
        for pi, p in enumerate(pls[i]):
            m = p["mask"]
            for bit in range(H * W):
                if m >> bit & 1:
                    cover[bit].append((i, pi))
    # 같은 모양 그룹: 배치 순서 고정을 위해 그룹 내에서는 낮은 인덱스부터 사용
    shape_key = {}
    for i, s in enumerate(shapes):
        shape_key.setdefault(s, []).append(i)
    same_prev = [False] * n
    for s, idxs in shape_key.items():
        for a in idxs[1:]:
            same_prev[a] = True

    first_solution = [None]
    count = [0]
    nodes = [0]

    def rec(board_mask, remaining, chosen):
        nodes[0] += 1
        if nodes[0] > nodes_cap or count[0] >= limit:
            return
        if board_mask == full:
            count[0] += 1
            if first_solution[0] is None:
                first_solution[0] = [dict(chosen[i]) for i in range(n)]
            return
        # 빈 칸 중 후보가 가장 적은 칸 선택
        best_bit = -1
        best_opts = None
        empty = full & ~board_mask
        b = empty
        while b:
            low = b & -b
            bit = low.bit_length() - 1
            b ^= low
            opts = []
            for (i, pi) in cover[bit]:
                if i in remaining:
                    p = pls[i][pi]
                    if (p["mask"] & board_mask) == 0:
                        opts.append((i, pi))
            if best_opts is None or len(opts) < len(best_opts):
                best_opts = opts
                best_bit = bit
                if len(opts) == 0:
                    break
        if not best_opts:
            return
        tried_shapes = set()
        for (i, pi) in best_opts:
            s = shapes[i]
            if s in tried_shapes and same_prev[i]:
                continue
            # 같은 모양 그룹에서 '가장 낮은 남은 인덱스'만 사용하도록 강제
            grp = shape_key[s]
            lowest = next((g for g in grp if g in remaining), None)
            if lowest != i:
                continue
            tried_shapes.add(s)
            p = pls[i][pi]
            remaining.remove(i)
            chosen[i] = {"k": kinds[i], "r": p["r"], "c": p["c"], "rot": p["rot"]}
            rec(board_mask | p["mask"], remaining, chosen)
            remaining.add(i)
            chosen[i] = None
            if count[0] >= limit or nodes[0] > nodes_cap:
                return

    rec(0, set(range(n)), [None] * n)
    return {"count": count[0], "capped": count[0] >= limit or nodes[0] > nodes_cap, "solution": first_solution[0],
            "nodes": nodes[0]}


def area_check(stage):
    total = stage["H"] * stage["W"] - len(stage["blocked"])
    used = sum(SHAPE_AREA[shape_of(k)] for k in stage["pieces"])
    return total, used


def verify(stages=None, want_solution=True, limit=2000):
    stages = stages or STAGES
    report = []
    ok_all = True
    for st in stages:
        total, used = area_check(st)
        res = solve_stage(st, limit=limit) if total == used else {"count": 0, "capped": False, "solution": None, "nodes": 0}
        ok = total == used and res["count"] > 0
        ok_all = ok_all and ok
        # 해답 자체를 독립적으로 재검증(모양·회전·겹침·장애물)
        sol_ok = False
        if res["solution"]:
            board_mask = 0
            full = 0
            blocked = set(map(tuple, st["blocked"]))
            for r in range(st["H"]):
                for c in range(st["W"]):
                    if (r, c) not in blocked:
                        full |= 1 << (r * st["W"] + c)
            good = True
            for s in res["solution"]:
                k = s["k"]
                cells0 = norm(SHAPES[shape_of(k)])
                for _ in range(s["rot"] % 4):
                    cells0 = rot90(cells0)
                h = max(r for r, c in cells0) + 1
                w = max(c for r, c in cells0) + 1
                for dr, dc in cells0:
                    rr, cc = s["r"] + dr, s["c"] + dc
                    if rr < 0 or cc < 0 or rr >= st["H"] or cc >= st["W"] or (rr, cc) in blocked:
                        good = False
                        break
                    bit = 1 << (rr * st["W"] + cc)
                    if board_mask & bit:
                        good = False
                        break
                    board_mask |= bit
            sol_ok = good and board_mask == full
            ok_all = ok_all and sol_ok
        row = {"no": st["no"], "ko": st["ko"], "grid": f'{st["H"]}x{st["W"]}', "blocked": len(st["blocked"]),
               "pieces": len(st["pieces"]), "cells": total, "area": used,
               "solutions": res["count"], "capped": res["capped"], "nodes": res["nodes"],
               "ok": ok, "solutionValid": sol_ok}
        report.append(row)
        print(f'#{st["no"]:>2} {st["ko"]:<8} {st["H"]}x{st["W"]} blk={len(st["blocked"])} '
              f'pieces={len(st["pieces"]):>2} area={used}/{total} sols={res["count"]}{"+" if res["capped"] else ""} '
              f'nodes={res["nodes"]} {"OK" if ok and sol_ok else "FAIL"}')
        if want_solution and res["solution"]:
            st["sol"] = res["solution"]
    return ok_all, report


def emit_data(stages=None):
    stages = stages or STAGES
    used = set()
    for s in stages:
        used.update(s["pieces"])
    kinds = {}
    for k, (shape, ko, en) in KINDS.items():
        if k in used:
            kinds[k] = {"shape": shape, "ko": ko, "en": en}
    data = {
        "shapes": SHAPES,
        "kinds": kinds,
        "stages": [
            {"no": s["no"], "key": s["key"], "ko": s["ko"], "en": s["en"], "H": s["H"], "W": s["W"],
             "blocked": s["blocked"], "pieces": s["pieces"], "sol": s.get("sol")}
            for s in stages
        ],
    }
    return data


def build_html():
    data = emit_data()
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    html = open(HTML, encoding="utf-8").read()
    i = html.find(MARK_BEGIN)
    j = html.find(MARK_END)
    assert i >= 0 and j > i, "tidy/index.html 에 데이터 마커가 없습니다"
    new = html[: i + len(MARK_BEGIN)] + "\n" + js + "\n" + html[j:]
    open(HTML, "w", encoding="utf-8").write(new)
    print(f"injected data into tidy/index.html ({len(js):,} bytes)")


# ─────────────────────────── 개발용 탐색기 ───────────────────────────
def _canon_tiling(st):
    return st


def search_stage(spec, tries=4000, seed=1, want_sol_count=None, limit=400):
    """spec: {H,W,blocked,pool:[kind...],n} — 영역 합이 맞는 서로 다른 kind 조합을 무작위로 뽑아
    해답 개수를 세어 후보를 반환한다."""
    rng = random.Random(seed)
    H, W, blocked, pool, n = spec["H"], spec["W"], spec["blocked"], spec["pool"], spec["n"]
    target = H * W - len(blocked)
    best = []
    for t in range(tries):
        ks = rng.sample(pool, n)
        if sum(SHAPE_AREA[shape_of(k)] for k in ks) != target:
            continue
        st = {"H": H, "W": W, "blocked": blocked, "pieces": ks}
        res = solve_stage(st, limit=limit)
        if res["count"] == 0:
            continue
        best.append((res["count"], res["capped"], ks, res["solution"]))
        print(f"try {t}: sols={res['count']}{'+' if res['capped'] else ''} {ks}")
        if want_sol_count is not None and (res["count"] == want_sol_count or (want_sol_count == -1 and res["count"] == 1)):
            break
    return best


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "verify"
    if cmd == "verify":
        ok, report = verify(limit=int(sys.argv[2]) if len(sys.argv) > 2 else 2000)
        print("ALL OK" if ok else "SOME FAILED")
        sys.exit(0 if ok else 1)
    elif cmd == "build":
        ok, report = verify(limit=4000)
        if not ok:
            print("스테이지 검증 실패 — 주입 중단")
            sys.exit(1)
        json.dump(emit_data(), open(DATA_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        build_html()
    else:
        print(__doc__)
