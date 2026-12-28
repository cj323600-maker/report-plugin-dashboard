#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
원천 파일 점검기 (일보 원천 4종 · 경매 전체 데이터)

사용법
    python3 -I source_check.py <원천 폴더, 예: 일보/run18/new> [--date YYYY-MM-DD] [--round | --all]

점검할 종류
    (없음)   일보 원천 4종: 출품관리_ · 매입관리_ · 매출관리_ · 공매 전체 데이터_
    --round  회차 결과: 경매 전체 데이터_ 만
    --all    위 5종 모두
점검 항목
  1. 필요한 원천 종류가 모두 있는지 (파일명 접두어 기준)
  2. 같은 종류가 여러 개면 파일 이름의 시각이 가장 늦은 것을 최신으로 보고 나머지는 중복
  3. 파일 이름의 날짜(YYMMDDHHMMSS, 예 261227181500 = 2026-12-27 18:15)가 기준일과 같은지
     이름에 날짜가 없을 때만 수정 시각(한국 시각)을 쓴다. 수정 시각은 받은 날이라 자료 날짜가 아닐 수 있다.
  4. 파일이 비어 있지 않은지

상태: 최신 · 이전날짜(기준일보다 이름) · 뒷날짜(기준일보다 늦음, 경매 다음 날 집계면 정상) · 날짜모름 · 중복 · 빈파일
종료 코드: 0 = 모두 있고 기준일 이후 자료, 1 = 빠졌거나 빈 파일, 3 = 있지만 기준일보다 이른 파일(다시 받을지 확인)
개인정보 보호: 파일 내용(셀 값)은 열지 않는다. 파일 이름 · 크기 · 수정 시각만 본다.
"""
import datetime as dt
import os
import re
import sys
import unicodedata

KST = dt.timezone(dt.timedelta(hours=9))
DAILY_KINDS = ["출품관리_", "매입관리_", "매출관리_", "공매 전체 데이터_"]
ROUND_KINDS = ["경매 전체 데이터_"]
EXTS = (".xlsx", ".xlsm", ".xls", ".csv")
STAMP_RX = re.compile(r"_(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})(?!\d)")  # ERP가 붙이는 YYMMDDHHMMSS
DATE_RX = re.compile(r"(?<!\d)(20\d{2})[-_.]?(\d{2})[-_.]?(\d{2})(?!\d)")      # 손으로 붙인 날짜(20261205 · 2026-12-05)


def file_time(name: str, mtime: float):
    """(시각, 근거). 파일 이름의 날짜를 먼저 읽고, 맞는 날짜가 아니거나 없으면 수정 시각(한국 시각)을 쓴다."""
    for rx, base in ((STAMP_RX, 2000), (DATE_RX, 0)):
        for m in rx.finditer(name):
            v = [int(x) for x in m.groups()]
            try:
                return dt.datetime(base + v[0], *v[1:], tzinfo=KST), "파일명"
            except ValueError:
                continue
    return dt.datetime.fromtimestamp(mtime, KST), "수정 시각"


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    date = None
    if "--date" in argv:
        i = argv.index("--date")
        date = argv[i + 1] if i + 1 < len(argv) else None
        if date in args:
            args.remove(date)
    if not args:
        print(__doc__)
        return 2
    folder = args[0]
    try:
        day = dt.date.fromisoformat(date) if date else dt.datetime.now(KST).date()
    except ValueError:
        print(f"기준일은 YYYY-MM-DD 로 적는다: {date}")
        return 2
    kinds = DAILY_KINDS + ROUND_KINDS if "--all" in argv else ROUND_KINDS if "--round" in argv else DAILY_KINDS

    if not os.path.isdir(folder):
        print(f"폴더 없음: {folder}")
        return 1
    files = [f for f in os.listdir(folder) if f.lower().endswith(EXTS) and not f.startswith("~$")]

    missing = empty = old = 0
    print(f"기준일 {day} · 폴더 {folder}")
    print(f"{'원천':<16} {'상태':<6} {'파일':<44} {'날짜(근거)':<26} 크기(KB)")
    for k in kinds:
        rows = []
        for f in files:
            if unicodedata.normalize("NFC", f).startswith(k):  # 맥에서 올린 파일은 한글이 풀어 쓴 꼴
                p = os.path.join(folder, f)
                mt = os.path.getmtime(p)
                t, basis = file_time(f, mt)
                rows.append((basis == "파일명", t, mt, f, basis, os.path.getsize(p)))
        if not rows:
            missing += 1
            print(f"{k:<16} {'없음':<6}")
            continue
        rows.sort(key=lambda r: r[:3], reverse=True)
        for idx, (_, t, _, f, basis, nbytes) in enumerate(rows):
            state = "중복"
            if idx == 0:
                state = "최신" if t.date() == day else "뒷날짜" if t.date() > day else "이전날짜"
                if basis != "파일명" and state != "이전날짜":
                    state = "날짜모름"
                old += state == "이전날짜"
            if nbytes == 0:
                state, empty = "빈파일", empty + (idx == 0)
            stamp = t.strftime("%Y-%m-%d %H:%M") + f"({basis})"
            print(f"{k if idx == 0 else '':<16} {state:<6} {f[:44]:<44} {stamp:<26} {nbytes // 1024:,}")
    print(f"\n빠진 원천 {missing}종 · 빈 파일 {empty}종 · 기준일보다 이른 원천 {old}종")
    if old:
        print("이전날짜는 기준일 자료가 아니다. 다시 받을지 그대로 쓸지 정한 뒤 실행한다.")
    return 1 if missing or empty else 3 if old else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
