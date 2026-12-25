#!/usr/bin/env python3
"""딱 맞게 정리해! v2 — 소스 조각(tools/tidy_v2_src/*)을 합쳐 tidy/index.html 을 만들고
검증된 스테이지 데이터(tools/tidy_v2_stages.py)를 주입한다.

사용: python3 tools/tidy_v2_build.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(HERE, "tidy_v2_src")
OUT = os.path.join(ROOT, "tidy", "index.html")
PARTS = ["01_head.html", "02_body.html", "03_strings_art.js", "04_game.js"]

sys.path.insert(0, HERE)


def main():
    import tidy_v2_stages as S

    html = "\n".join(open(os.path.join(SRC, p), encoding="utf-8").read() for p in PARTS)
    open(OUT, "w", encoding="utf-8").write(html)
    print("wrote", os.path.relpath(OUT, ROOT), f"({len(html):,} chars)")

    ok, report = S.verify(limit=2000)
    if not ok:
        print("스테이지 검증 실패")
        sys.exit(1)
    import json
    data = S.emit_data()
    json.dump(data, open(S.DATA_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    S.build_html()
    print("stages verified:", len(report))


if __name__ == "__main__":
    main()
