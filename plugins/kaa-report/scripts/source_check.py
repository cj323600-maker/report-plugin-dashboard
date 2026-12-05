#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
원천 파일 점검기 (일보 원천 4종 · 경매 전체 데이터)

사용법
    python3 -I source_check.py <원천 폴더, 예: 일보/run18/new> [--date YYYY-MM-DD] [--round]

점검 항목
  1. 필요한 원천 종류가 모두 있는지 (파일명 접두어 기준)
       일보: 출품관리_ · 매입관리_ · 매출관리_ · 공매 전체 데이터_
       --round 지정 시: 경매 전체 데이터_
  2. 같은 종류가 여러 개면 가장 최신 것을 알려 주고 나머지는 경고
  3. 파일명 또는 수정 시각의 날짜가 기준일과 같은지 (다르면 경고)
  4. 파일이 비어 있지 않은지

개인정보 보호: 파일 내용(셀 값)은 열지 않는다. 파일 이름 · 크기 · 수정 시각만 본다.
종료 코드: 빠진 원천이 없으면 0, 있으면 1
"""
import datetime as dt
import os
import re
import sys

KST = dt.timezone(dt.timedelta(hours=9))
DAILY_KINDS = ["출품관리_", "매입관리_", "매출관리_", "공매 전체 데이터_"]
ROUND_KINDS = ["경매 전체 데이터_"]
EXTS = (".xlsx", ".xlsm", ".xls", ".csv")
DATE_RX = re.compile(r"(20\d{2})[-_.]?(\d{2})[-_.]?(\d{2})")


def file_date(name: str, mtime: float) -> tuple[str, str]:
    """파일명에 날짜가 있으면 그것을, 없으면 수정 시각(한국 시각)을 쓴다."""
    m = DATE_RX.search(name)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}", "파일명"
    return dt.datetime.fromtimestamp(mtime, KST).strftime("%Y-%m-%d"), "수정 시각"


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    folder = args[0]
    date = None
    if "--date" in argv:
        i = argv.index("--date")
        date = argv[i + 1] if i + 1 < len(argv) else None
        if date in args:
            args.remove(date)
    date = date or dt.datetime.now(KST).strftime("%Y-%m-%d")
    kinds = DAILY_KINDS + (ROUND_KINDS if "--round" in argv else [])

    if not os.path.isdir(folder):
        print(f"폴더 없음: {folder}")
        return 1
    files = [f for f in os.listdir(folder) if f.lower().endswith(EXTS) and not f.startswith("~$")]

    missing = 0
    print(f"기준일 {date} · 폴더 {folder}")
    print(f"{'원천':<16} {'상태':<6} {'파일':<44} {'날짜(근거)':<22} 크기(KB)")
    for k in kinds:
        cands = [f for f in files if f.startswith(k)]
        if not cands:
            missing += 1
            print(f"{k:<16} {'없음':<6}")
            continue
        cands.sort(key=lambda f: os.path.getmtime(os.path.join(folder, f)), reverse=True)
        for idx, f in enumerate(cands):
            p = os.path.join(folder, f)
            d, basis = file_date(f, os.path.getmtime(p))
            nbytes = os.path.getsize(p)
            size = nbytes // 1024
            state = "최신" if idx == 0 else "중복"
            if idx == 0 and d != date:
                state = "날짜차"
            if nbytes == 0:
                state = "빈파일"
            print(f"{k if idx == 0 else '':<16} {state:<6} {f[:44]:<44} {d + '(' + basis + ')':<22} {size:,}")
    print(f"\n빠진 원천 {missing}종. 상태가 '날짜차' · '중복' · '빈파일'이면 실행 전에 확인하십시오.")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
