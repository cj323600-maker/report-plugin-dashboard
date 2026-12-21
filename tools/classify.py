#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
사용중 · 필요 · 불필요 자동 분류 (build_catalog.py가 불러 쓴다. 단독 실행도 가능)

규칙 (registry/policy.json 숫자 사용)
  1. 최근 used_window_days(60일) 안에 used_min_count(1회) 이상 쓰였으면 → 사용중
  2. 예전에 쓰였지만 최근에는 안 쓰였으면 → past_use_class(2026.12.21부터 대기 = 꺼짐, 쓰면 다시 사용중)
  3. 쓰인 적 없으면 관리대장 · 카탈로그 지정값(필요 · 불필요 · 검토)을 따른다
  4. 필요로 지정했는데 stale_need_days(180일) 동안 안 쓰였으면 → 필요 유지 + '재검토' 표시
  5. 허브 플러그인(우리가 만든 것)은 불필요로 바뀌어도 자동 삭제하지 않고 '정리 후보'로만 표시

자동 설치 연결
  - 허브 플러그인 중 사용중 · 필요 → 원본 저장소 설정(templates/source-repo/.claude/settings.json)에서 켜기(true),
    불필요 → 끄기(false). 이 설정을 가진 저장소를 열면 Claude Code가 필요한 플러그인을 자동으로 설치 · 활성화한다.
  - 조직 카탈로그 플러그인(이름@synced)도 같은 설정 파일에서 켜고 끈다(2026.12.05 시험: 프로젝트 설정의
    "이름@synced": false 로 그 저장소 세션에서 꺼짐 확인). 사용중 · 필요 → 켜기, 대기 · 불필요 → 끄기.
    대기는 필요할 때 /kaa-report:skill-on 으로 그 PC · 세션에서만 켠다(.claude/settings.local.json).
    조직 전체 설정은 관리자만 바꿀 수 있어 dashboard/org-plugin-recommendations.md 권고안도 함께 만든다.
"""
import datetime as dt
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KST = dt.timezone(dt.timedelta(hours=9))
CLASSES = ["사용중", "필요", "대기", "검토", "불필요"]
ON = {"사용중", "필요"}
OFF = {"대기", "불필요"}


def load(p, default):
    try:
        with open(os.path.join(ROOT, p), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def d(s):
    y, m, dd = map(int, s.split("."))
    return dt.date(y, m, dd)


def category(skill):
    if skill.startswith("작업도구:"):
        return "작업 도구(스크립트)"
    if skill.startswith("mcp:"):
        return "연결 도구"
    if skill.startswith("agent:"):
        return "에이전트"
    return "스킬 · 명령"


def usage_by_plugin(usage):
    """스킬 이름 'plugin:skill' → 플러그인별 합계."""
    out = {}
    for skill, u in usage.get("skills", {}).items():
        if category(skill) != "스킬 · 명령":  # 작업 도구 · 연결 도구 · 에이전트는 플러그인 분류에 넣지 않음
            continue
        plugin = skill.split(":", 1)[0]
        p = out.setdefault(plugin, {"count": 0, "last_used": "", "skills": {}})
        p["count"] += u["count"]
        p["last_used"] = max(p["last_used"], u["last_used"])
        p["skills"][skill] = u
    return out


def decide(seed_class, use, policy, today, seeded):
    """한 대상의 최종 분류와 판단 근거를 돌려준다."""
    win = policy.get("used_window_days", 60)
    if use and use["last_used"]:
        recent = (today - d(use["last_used"])).days <= win
        if recent and use["count"] >= policy.get("used_min_count", 1):
            return "사용중", f"최근 {win}일 안에 사용(누적 {use['count']}회, 마지막 {use['last_used']})", False
        return policy.get("past_use_class", "필요"), f"과거 사용 이력 있음(마지막 {use['last_used']}, 최근 {win}일 미사용)", False
    cls = seed_class if seed_class in CLASSES else "검토"
    stale = False
    if cls == "필요" and seeded and (today - d(seeded)).days >= policy.get("stale_need_days", 180):
        stale = True
    return cls, "지정값(사용 기록 없음)", stale


def classify(hub_plugins, today=None):
    today = today or dt.datetime.now(KST).date()
    policy = load("registry/policy.json", {})
    usage = load("usage/usage.json", {"skills": {}})
    org = load("registry/org_plugins.json", {"plugins": {}})
    seeded = org.get("seeded", "")
    byp = usage_by_plugin(usage)
    rows = []
    for name, seed in org.get("plugins", {}).items():
        if seed.get("pinned"):  # 고정 지정: 사용 기록과 관계없이 지정값 유지(이름이 겹치는 이전판 등)
            cls, why, stale = seed["class"], "고정 지정", False
        else:
            cls, why, stale = decide(seed["class"], byp.get(name), policy, today, seeded)
        rows.append({"plugin": name, "scope": "조직 카탈로그", "class": cls, "seed": seed["class"],
                     "toggle": seed.get("toggle", True),
                     "reason": seed.get("reason", ""), "basis": why, "review": stale,
                     "uses": byp.get(name, {}).get("count", 0), "last_used": byp.get(name, {}).get("last_used", "")})
    for name in hub_plugins:
        cls, why, stale = decide("필요", byp.get(name), policy, today, seeded)
        rows.append({"plugin": name, "scope": "허브(자체 개발)", "class": cls, "seed": "필요",
                     "reason": "허브에서 개발 · 배포", "basis": why, "review": stale,
                     "uses": byp.get(name, {}).get("count", 0), "last_used": byp.get(name, {}).get("last_used", "")})
    # 카탈로그에 없는데 사용된 플러그인 → 필요 스킬 후보로 자동 편입
    known = {r["plugin"] for r in rows}
    for name, use in byp.items():
        if name not in known:
            cls, why, _ = decide("검토", use, policy, today, seeded)
            rows.append({"plugin": name, "scope": "미등록(사용 기록으로 발견)", "class": cls, "seed": "-",
                         "reason": "사용 기록에서 처음 발견", "basis": why, "review": False,
                         "uses": use["count"], "last_used": use["last_used"]})
    rows.sort(key=lambda r: (CLASSES.index(r["class"]), -r["uses"], r["plugin"]))
    descs = load("registry/usage_desc.json", {"items": {}}).get("items", {})
    top = sorted(usage.get("skills", {}).items(), key=lambda kv: (-kv[1]["count"], kv[0]))
    out = []
    for k, v in top:
        recent = sum(n for day, n in v.get("daily", {}).items() if (today - d(day)).days < 7)
        repos = sorted(v.get("repos", {}).items(), key=lambda kv: -kv[1])
        out.append({"skill": k, "category": category(k), "count": v["count"], "recent7": recent,
                    "first_used": v.get("first_used", ""), "last_used": v.get("last_used", ""),
                    "repos": [r for r, _ in repos[:3]],
                    "desc": descs.get(k, {}).get("desc", "")})
    return rows, out


def write_outputs(rows, hub_marketplace="kaa-tools", hub_repo="cj323600-maker/report-plugin-dashboard"):
    """자동 설치 설정 템플릿과 관리자 권고안을 쓴다."""
    enabled = {}
    for r in rows:
        if r["scope"] == "허브(자체 개발)":
            enabled[f"{r['plugin']}@{hub_marketplace}"] = r["class"] != "불필요"
        elif r.get("toggle", True) and r["class"] in ON | OFF:
            # 조직 플러그인: 사용중 · 필요 켜기, 대기 · 불필요 끄기 (검토는 건드리지 않음)
            enabled[f"{r['plugin']}@synced"] = r["class"] in ON
    settings = {"extraKnownMarketplaces": {hub_marketplace: {"source": {"source": "github", "repo": hub_repo}}},
                "enabledPlugins": dict(sorted(enabled.items())),
                # 사용 기록 훅: 답을 마칠 때마다 스킬 · 작업 도구 이름만 기록 → 사용 순위 실시간 반영
                "hooks": {"Stop": [{"hooks": [{"type": "command", "timeout": 20,
                                               "command": 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/kaa_usage.py"'}]}],
                          # 플러그인 자동 끄기: 쓸 때 켠 플러그인을 7일 미사용이면 다시 끔(tools/plugin_auto.py)
                          "SessionStart": [{"hooks": [{"type": "command", "timeout": 30,
                                                       "command": 'python3 "$CLAUDE_PROJECT_DIR/tools/plugin_auto.py" sweep'}]}]}}
    hook_src = os.path.join(ROOT, "templates", "source-repo", ".claude", "hooks", "kaa_usage.py")
    if os.path.exists(hook_src):  # 허브 자신도 같은 훅으로 기록
        os.makedirs(os.path.join(ROOT, ".claude", "hooks"), exist_ok=True)
        with open(hook_src, encoding="utf-8") as a, open(os.path.join(ROOT, ".claude", "hooks", "kaa_usage.py"), "w", encoding="utf-8") as b:
            b.write(a.read())
    for p in ("templates/source-repo/.claude/settings.json", ".claude/settings.json"):
        full = os.path.join(ROOT, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
            f.write("\n")

    org = [r for r in rows if r["scope"] != "허브(자체 개발)"]
    lines = ["# 조직 플러그인 권고안 (관리자용)", "",
             "claude.ai 조직 설정의 플러그인 메뉴에서 아래대로 켜고 끈다. 사용 기록에 따라 자동으로 다시 만들어진다.", ""]
    for cls, title in (("사용중", "켜기 유지 (실제 사용 중)"), ("필요", "켜기 (업무에 필요)"),
                       ("대기", "평소 끄기 · 필요할 때 켜기"), ("검토", "판단 필요"),
                       ("불필요", "끄기 (업무 관련성 낮음)")):
        part = [r for r in org if r["class"] == cls]
        lines += [f"## {title} · {len(part)}개", "", "| 플러그인 | 사용 횟수 | 근거 | 비고 |", "|---|---:|---|---|"]
        lines += [f"| {r['plugin']} | {r['uses']:,} | {r['basis']} | {r['reason']}{' · 재검토' if r['review'] else ''} |" for r in part]
        lines.append("")
    with open(os.path.join(ROOT, "dashboard", "org-plugin-recommendations.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    m = load(".claude-plugin/marketplace.json", {"plugins": []})
    rows, _ = classify([p["name"] for p in m["plugins"]])
    os.makedirs(os.path.join(ROOT, "dashboard"), exist_ok=True)
    write_outputs(rows)
    for c in CLASSES:
        print(c, sum(r["class"] == c for r in rows))
