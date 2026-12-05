#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
스킬 사용 기록 집계 → usage/usage.json

사용법
    python3 tools/ingest_usage.py <usage.jsonl> [...]

- 각 줄 {"ts","skill","repo"}를 스킬별 사용 횟수 · 처음 · 마지막 사용일 · 월별 횟수 · 저장소별 횟수로 합친다.
- 같은 기록(시각 + 스킬 + 저장소)을 다시 넣어도 두 번 세지 않는다(seen 해시 목록).
- 사람을 식별하는 값은 저장하지 않는다.
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "usage", "usage.json")


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    data = {"skills": {}, "seen": []}
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            data.update(json.load(f))
    seen = set(data.get("seen", []))
    added = 0
    for path in argv:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    ts, skill, repo = r["ts"], r["skill"], r.get("repo", "")
                except Exception:
                    continue
                h = hashlib.sha1(f"{ts}|{skill}|{repo}".encode()).hexdigest()[:12]
                if h in seen:
                    continue
                seen.add(h)
                day, month = ts[:10].replace("-", "."), ts[:7]
                s = data["skills"].setdefault(skill, {"count": 0, "first_used": day, "last_used": day, "monthly": {}, "repos": {}})
                s["count"] += 1
                s["first_used"] = min(s["first_used"], day)
                s["last_used"] = max(s["last_used"], day)
                s["monthly"][month] = s["monthly"].get(month, 0) + 1
                if repo:
                    s["repos"][repo] = s["repos"].get(repo, 0) + 1
                added += 1
    data["seen"] = sorted(seen)
    data["skills"] = dict(sorted(data["skills"].items()))
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"새 기록 {added}건 반영 · 스킬 {len(data['skills'])}개")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
