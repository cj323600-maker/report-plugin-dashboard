---
description: 협회 자료(주간 속보 · 월간)를 받아 국내 경매장 시장 화면과 일보 · 주보 타 경매장 탭 갱신
argument-hint: "[받은 협회 엑셀 파일]"
---
대상: $ARGUMENTS

1. 시장/README.md의 "새 자료가 왔을 때"를 읽고 그 순서를 따른다. 이 명령과 다르면 그 문서가 우선이다. 파일이 없으면 협회 주간 속보(매주) 또는 월간 자료를 요청하고 멈춘다.
2. 당사 값은 협회 제출값이 아니라 출품 및 낙찰 추이(출품낙찰추이/mon/trend3y.json)에서 온다. 추이가 최신 회차인지 먼저 확인한다.
3. 주간 속보: 시장 폴더에서 `python3 parse_weekly.py <받은 xlsx>` → `python3 build_market.py`. 월간: 협회_9개사_월간_2023_2026.csv에 새 달을 더한 뒤 `python3 build_market.py`. 고치기 전 CSV를 백업한다.
4. 협회 입력 오류는 tools/market_src.py가 바로잡고 까닭을 시장/협회_바로잡은값.csv에 남긴다. "market_src 확인 필요"가 나오면 손으로 고치지 말고 어느 경매장 · 어느 달인지 사용자에게 알린다. 지난 주 값이 협회에서 바뀐 것도 이전 값과 함께 알린다.
5. 게시: 시장/국내경매장_시장.html → the-other-dashboard/kmarket/index.html. 일보는 `python3 tools/market_lines.py <일보 index.html>`, 주보는 day_tabs → after_talk(주보에 실린 경매일) → pcfit 순서로 타 경매장 탭을 맞춘다. 워크스페이스는 /kaa-report:deploy 4번을 따른다.
6. 점검: `python3 tools/kaa_check.py 시장=시장/국내경매장_시장.html 일보=<일보 index.html> 주보=<주보 index.html>` 이상 0. 점유율 합은 100.0이어야 한다.
7. 자료 저장소: `python3 tools/data_sync.py`로 kaa-data에 맞추고, 카봇 자료는 /kaa-report:bot 1번으로 새로 만든다.
8. 보고: 시장 출품 · 낙찰 · 낙찰률과 당사 점유율 · 순위를 직전 주(또는 전월 · 전년 같은 달)와 함께 적고, 자료 기준(협회 발표 값인지 바로잡은 값인지)을 밝힌다.
