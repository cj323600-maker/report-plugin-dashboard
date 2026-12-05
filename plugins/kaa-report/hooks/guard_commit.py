#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
커밋·푸시 전 보안 가드 (PreToolUse 훅)

목적
- 원천 엑셀(일보/run18/new/*.xlsx 등)과 개인정보 해시 파일(tools/pii_hash.json)이
  실수로 git 저장소에 올라가는 것을 막는다.
- 클라우드 세션에서는 원천 파일을 업로드해 작업하므로 사고 위험이 로컬보다 크다.

동작
- Bash 도구로 실행하려는 명령에 `git commit`, `git push`, `git add` 가 들어 있으면 검사한다.
- git add: 명령 문자열에 금지 경로가 직접 들어 있으면 차단한다.
- git commit / push: 스테이징(커밋 대기)된 파일 목록을 확인해 금지 파일이 있으면 차단한다.
- 차단 시 종료 코드 2와 함께 사유를 stderr로 알린다(Claude Code 규약).
- 파일 내용은 읽지 않는다. 파일 이름만 본다.
"""
import json
import re
import subprocess
import sys

# 저장소에 올리면 안 되는 파일 패턴 (경로 문자열 기준, 정규식)
BLOCK_PATTERNS = [
    r"(^|/)run18/new/[^/]+\.(xlsx|xlsm|xls|csv)$",  # 일보 원천 파일
    r"(^|/)tools/pii_hash\.json$",                  # 개인정보 해시
    r"\.(xlsx|xlsm|xls)$",                          # 그 외 모든 엑셀 원천(보수적으로 차단)
]
# 예외로 허용할 경로(템플릿 등). 필요하면 저장소 CLAUDE.md 기준으로 추가한다.
ALLOW_PATTERNS = [
    r"(^|/)templates?/",
]


def is_blocked(path: str) -> bool:
    p = path.strip().strip('"').strip("'")
    if any(re.search(a, p) for a in ALLOW_PATTERNS):
        return False
    return any(re.search(b, p, re.IGNORECASE) for b in BLOCK_PATTERNS)


def staged_files(cwd: str | None) -> list[str]:
    try:
        out = subprocess.run(
            ["git", "diff", "--cached", "--name-only"],
            cwd=cwd or None, capture_output=True, text=True, timeout=10,
        )
        return [l for l in out.stdout.splitlines() if l.strip()]
    except Exception:
        return []


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0  # 입력을 읽지 못하면 막지 않는다(다른 작업 방해 방지)

    if data.get("tool_name") != "Bash":
        return 0
    cmd = (data.get("tool_input") or {}).get("command", "")
    if not re.search(r"\bgit\b", cmd):
        return 0

    hits: list[str] = []

    # 1) git add 명령에 금지 경로를 직접 적은 경우
    if re.search(r"\bgit\s+add\b", cmd):
        for tok in re.split(r"\s+", cmd):
            if tok.startswith(":!") or tok.startswith(":(exclude)"):
                continue  # 제외 지정(pathspec)은 오히려 안전한 쪽
            if is_blocked(tok):
                hits.append(tok)

    # 2) commit / push 직전에는 실제 스테이징 목록을 확인
    if re.search(r"\bgit\s+(commit|push)\b", cmd):
        hits += [f for f in staged_files(data.get("cwd")) if is_blocked(f)]

    if hits:
        uniq = sorted(set(hits))
        sys.stderr.write(
            "[kaa-report 보안 가드] 원천 엑셀 또는 개인정보 해시 파일은 저장소에 올릴 수 없습니다.\n"
            + "\n".join(f"  - {h}" for h in uniq)
            + "\n해결: `git restore --staged <파일>` 로 스테이징에서 빼고, "
              "`git add -A . ':!일보/run18/new'` 처럼 제외 지정으로 다시 올리십시오.\n"
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
