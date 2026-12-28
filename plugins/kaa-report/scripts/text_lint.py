#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
보고서 HTML 문구 점검기 (kaa-writing-rules 자동 점검)

사용법
    python3 -I text_lint.py 파일1.html [파일2.html ...] [--json]

점검 항목 (kaa-writing-rules/SKILL.md 기준)
  [오류] 질문형 제목, "우리 ~", 금지어(결국·본질·핵심은·셈이다·체감·선임),
         과장어(최고·최대·최저·급락), 느낌표, 화살표 문장, 백만원 표기,
         내부 산식 이름(산식 vN), 화면 자신을 가리키는 말, FC(시너지), 회사 단위 곳·개사,
         이전 조직 이름, 옛 화면 이름(매칭 테이블 등), 브라우저 기본 알림창(alert·confirm·prompt),
         개인정보로 보이는 값(전화번호·이메일·사업자번호)
  [확인] 단위 없는 표 머리글(대·개소·%·억원·건 등이 없는 숫자열 머리글)

종료 코드: 오류가 0건이면 0, 1건 이상이면 1 (배포 전 점검 스크립트에 끼워 쓰기 위함)
외부 라이브러리 없이 표준 라이브러리만 사용한다. 파일은 읽기만 하고 고치지 않는다.
"""
import html
import json
import re
import sys
from html.parser import HTMLParser

HEADING_TAGS = {"title", "h1", "h2", "h3", "h4", "h5", "h6", "th", "caption", "summary", "button", "label"}
SKIP_TAGS = {"script", "style", "noscript", "svg"}

# (규칙 이름, 정규식, 적용 범위: "heading" 또는 "all")
ERROR_RULES = [
    ("질문형 제목", re.compile(r"(\?|？|까\s*$|나요\s*$|을까|ㄹ까)"), "heading"),
    ('"우리 ~" 표현', re.compile(r"(^|[\s(·])우리(\s|가|는|의|를|도)"), "all"),
    ("금지어", re.compile(r"결국|본질|핵심은|셈이다|체감|선임"), "all"),
    ("과장어", re.compile(r"최고|최대|최저|급락"), "all"),
    ("느낌표", re.compile(r"[!！]"), "all"),
    ("화살표 문장", re.compile(r"[가-힣]\s*(→|->|⇒)\s*[가-힣]"), "all"),
    ("백만원 표기", re.compile(r"백만\s*원"), "all"),
    ("내부 산식 이름", re.compile(r"산식\s*v\d", re.IGNORECASE), "all"),
    ("애매한 표현", re.compile(r"묵은\s*차"), "all"),
    ("화면 자신을 가리키는 말", re.compile(r"·\s*이 화면|지금 보는 화면"), "all"),
    ("이전 조직 이름", re.compile(r"Auction\s?(운영|영업)\s?사업부"), "all"),
    ("옛 화면 이름", re.compile(r"수요\s?-?\s?공급\s?(분석|매칭)\s?테이블|매칭\s?테이블"), "all"),
    ("팀 표기", re.compile(r"FC\(시너지\)|경매운영\(FC\)"), "all"),
    ("회사 단위(개소로)", re.compile(r"\d\s?개사(?![가-힣])|(회원사|상사|업체|출품처|거래처)\s?\d[\d,]*\s?곳"), "all"),
    ("개인정보 의심(전화번호)", re.compile(r"\b01[016789]-?\d{3,4}-?\d{4}\b"), "all"),
    ("개인정보 의심(이메일)", re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "all"),
    ("개인정보 의심(사업자번호)", re.compile(r"\b\d{3}-\d{2}-\d{5}\b"), "all"),
]
# 스크립트 안의 브라우저 기본 알림창. kaaKD.confirm 같은 자체 창 메서드와 함수 정의는 걸리지 않는다
ALERT = re.compile(r"(?<![\w.$])(?<!function )(?:window\.)?(?:alert|confirm|prompt)\(")
SCRIPT = re.compile(r"<script\b[^>]*>(.*?)</script>", re.S | re.I)
UNIT_HINT = re.compile(r"(대|개소|곳|%|억원|원|건|회|일|주|월|년|명|종|배|p|pt|점|비중|률|율|순위|구분|항목|이름|명칭|회차|날짜|기간|팀|지역|차종|모델|회원사)")


class Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.items: list[tuple[str, str, int, bool]] = []  # (범위, 텍스트, 줄번호, 표 머리글 여부)
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self.skip += 1
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS and self.skip:
            self.skip -= 1
        if tag in self.stack:
            while self.stack and self.stack.pop() != tag:
                pass

    def handle_data(self, data):
        if self.skip:
            return
        text = " ".join(data.split())
        if not text:
            return
        scope = "heading" if any(t in HEADING_TAGS for t in self.stack) else "body"
        self.items.append((scope, text, self.getpos()[0], "th" in self.stack))


def lint(path: str) -> dict:
    with open(path, encoding="utf-8", errors="replace") as f:
        src = f.read()
    c = Collector()
    c.feed(src)

    errors, checks = [], []
    for scope, text, line, is_th in c.items:
        for name, rx, where in ERROR_RULES:
            if where == "heading" and scope != "heading":
                continue
            m = rx.search(text)
            if m:
                # 개인정보 의심 값은 원문을 출력하지 않고 가린다
                shown = text if not name.startswith("개인정보") else rx.sub("[가림]", text)
                errors.append({"규칙": name, "줄": line, "문구": shown[:80]})
        # 표 머리글 중 숫자 열로 보이는데 단위 낱말이 없는 경우
        if is_th and re.fullmatch(r"[가-힣A-Za-z ]{1,12}", text) and not UNIT_HINT.search(text):
            if re.search(r"(출품|낙찰|매출|이익|금액|수량|대수|건수|평균|합계|누계)", text):
                checks.append({"규칙": "단위 없는 머리글", "줄": line, "문구": text})

    for sm in SCRIPT.finditer(src):
        for m in ALERT.finditer(sm.group(1)):
            errors.append({"규칙": "브라우저 기본 알림창", "줄": src.count("\n", 0, sm.start(1) + m.start()) + 1, "문구": m.group(0)})

    return {"파일": path, "오류": errors, "확인": checks}


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    files = [a for a in argv if not a.startswith("--")]
    if not files:
        print(__doc__)
        return 2
    results = [lint(p) for p in files]
    total_err = sum(len(r["오류"]) for r in results)

    if as_json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print(f"{'파일':<40} {'오류':>4} {'확인':>4}")
        for r in results:
            print(f"{r['파일'][-40:]:<40} {len(r['오류']):>4} {len(r['확인']):>4}")
        for r in results:
            for kind in ("오류", "확인"):
                for it in r[kind]:
                    print(f"[{kind}] {r['파일']}:{it['줄']} {it['규칙']} | {html.unescape(it['문구'])}")
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
