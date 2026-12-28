#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
커밋 · 푸시 전 보안 가드 (PreToolUse 훅)

목적
- 원천 엑셀(일보/run18/new/*.xlsx 등)과 개인정보 해시 파일(tools/pii_hash.json)이
  실수로 git 저장소에 올라가는 것을 막는다. 저장소 .gitignore와 함께 두 겹으로 막는다.
- 클라우드 세션에서는 원천 파일을 업로드해 작업하므로 사고 위험이 로컬보다 크다.

동작
- Bash 명령을 따옴표 · 여러 줄 입력(<<) · 괄호까지 구분해 조각으로 나누고, 실제로 실행되는 git 명령만 본다.
  글자 안에 'git add'와 엑셀 이름이 함께 있을 뿐인 명령(grep · echo · 커밋 메시지)은 막지 않는다.
- git add   : 적은 경로와, 그 명령으로 올라갈 파일(바뀐 파일 · 새 파일, .gitignore 제외)을 본다.
              한 줄에 git add와 git commit이 함께 있어도 add 단계에서 걸린다.
- git commit: 스테이징된 파일과, -a · 경로 지정으로 함께 올라갈 파일을 본다.
- git push  : 스테이징된 파일과, 아직 올리지 않은 커밋에 든 원천(run18/new · pii_hash.json)을 본다.
- 'cd 폴더 && git …' · 'git -C 폴더 …' · 'for d in …'은 그 폴더에서 확인한다.
- 차단 시 종료 코드 2와 함께 사유를 stderr로 알린다(Claude Code 규약).
- 파일 내용은 읽지 않는다. 파일 이름만 본다. 확인에 실패하면(시간 초과 등) 다른 작업을 막지 않는다.
"""
import json
import os
import re
import subprocess
import sys
import time
import unicodedata

# 저장소에 올리면 안 되는 파일 패턴 (경로 문자열 기준, 정규식)
SOURCE_PATTERNS = [
    r"(^|/)run18/new/[^/]+\.(xlsx|xlsm|xls|csv)$",  # 일보 원천 파일
    r"(^|/)tools/pii_hash\.json$",                  # 개인정보 해시
]
BLOCK_PATTERNS = SOURCE_PATTERNS + [
    r"\.(xlsx|xlsm|xls)$",                          # 그 외 모든 엑셀 원천(보수적으로 차단)
]
# 예외로 허용할 경로. 폴더째로 풀지 않고 저장소에 두기로 정한 파일만 적는다.
ALLOW_PATTERNS = [
    r"(^|/)templates?/",
    r"(^|/)일보/run18/_설정/(목표|수수료기준)[^/]*\.xlsx$",  # 팀별 목표 · 수수료 기준(직접 만든 설정, 원천 아님)
]
EXCLUDE = (":!", ":^", ":(exclude)", ":(exclude,")
WRAPPERS = {"sudo", "time", "command", "env", "nohup", "xargs", "timeout", "nice", "exec",
            "if", "then", "elif", "else", "while", "until", "do", "!", "{"}
END = time.time() + 11  # 훅 제한 시간(15초) 안에 끝낸다


def is_blocked(path: str, patterns=BLOCK_PATTERNS) -> bool:
    p = unicodedata.normalize("NFC", path.strip())
    if any(re.search(a, p) for a in ALLOW_PATTERNS):
        return False
    return any(re.search(b, p, re.IGNORECASE) for b in patterns)


# ---- 명령 나누기 ----
def split(cmd: str) -> list:
    """명령을 조각 목록으로 나눈다. 조각 = 낱말 목록, '(' · ')'는 그대로 둔다.
    낱말 = (글자, 변수 자리를 펼쳐도 되는지). 작은따옴표 안의 $는 펼치지 않는다."""
    cmd = cmd.replace("\\\n", " ")
    # 여러 줄 입력(<<표시 … 표시)의 본문은 명령이 아니므로 뺀다
    cmd = re.sub(r"<<-?[ \t]*(['\"]?)(\w+)\1([^\n]*)\n(?:.*?\n)??[ \t]*\2(?=\W|$)", r" \3\n", cmd, flags=re.S)
    out, words, cur, has, live, i = [], [], "", False, False, 0

    def word():
        nonlocal cur, has, live
        if has:
            words.append((cur, live))
        cur, has, live = "", False, False

    def end():
        nonlocal words
        word()
        if words:
            out.append(words)
        words = []

    while i < len(cmd):
        c = cmd[i]
        if c == "'":
            j = cmd.find("'", i + 1)
            j = len(cmd) if j < 0 else j
            cur, has, i = cur + cmd[i + 1:j], True, j + 1
        elif c == '"':
            i, has = i + 1, True
            while i < len(cmd) and cmd[i] != '"':
                if cmd[i] == "\\" and i + 1 < len(cmd):
                    i += 1
                elif cmd[i] in "$`":
                    live = True
                cur += cmd[i]
                i += 1
            i += 1
        elif c == "\\" and i + 1 < len(cmd):
            cur, has, i = cur + cmd[i + 1], True, i + 2
        elif c == "$" and cmd[i + 1:i + 2] == "(":  # $( … ) 안의 명령도 따로 본다
            depth, j = 1, i + 2
            while j < len(cmd) and depth:
                depth += {"(": 1, ")": -1}.get(cmd[j], 0)
                j += 1
            out += ["("] + split(cmd[i + 2:j - 1]) + [")"]
            cur, has, live, i = cur + "$(…)", True, True, j
        elif c in ";&|\n":
            if c == "&" and (cur.endswith(">") or cmd[i + 1:i + 2] == ">"):  # 2>&1 · &>
                cur, has, i = cur + c, True, i + 1
                continue
            end()
            i += 1
        elif c in "()":
            end()
            out.append(c)
            i += 1
        elif c.isspace():
            word()
            i += 1
        elif c == "#" and not has:
            j = cmd.find("\n", i)
            i = len(cmd) if j < 0 else j
        else:
            if c in "$`":
                live = True
            cur, has, i = cur + c, True, i + 1
    end()
    return out


def expand(w, env: dict) -> list:
    """낱말의 변수 자리를 아는 값으로 바꾼 목록. 모르는 변수가 남으면 None."""
    text, live = w
    if text == "~" or text.startswith("~/"):
        text = os.path.expanduser("~") + text[1:]
    if not live:
        return [text]
    vals = [text]
    for _ in range(4):
        nxt = []
        for v in vals:
            m = re.search(r"\$\{(\w+)\}|\$(\w+)", v)
            if not m:
                nxt.append(v)
                continue
            for r in env.get(m.group(1) or m.group(2), [None])[:12]:
                nxt.append(None if r is None else v[:m.start()] + r + v[m.end():])
        if None in nxt:
            return [None] + [v for v in nxt if v and "$" not in v]
        vals = nxt
    return [None if "$" in v or "`" in v else v for v in vals]


# ---- git에 묻기 ----
def git(cwd, *args) -> list:
    if time.time() > END:
        return []
    try:
        r = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=cwd or None, capture_output=True,
                           stdin=subprocess.DEVNULL, timeout=max(1, END - time.time()),
                           env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})
        return [x for x in r.stdout.decode("utf-8", "replace").split("\0") if x] if r.returncode == 0 else []
    except Exception:
        return []


def staged(cwd) -> list:
    return git(cwd, "diff", "--cached", "--name-only", "-z", "--diff-filter=d")  # 지우는 것은 막지 않음


def pending(cwd, specs=(), tracked=False, ignored=False) -> list:
    """아직 스테이징하지 않은 바뀐 파일 · 새 파일(add 하면 올라갈 것)."""
    a = ["status", "--porcelain", "-z", "-uno" if tracked else "-uall"] + (["--ignored"] if ignored else [])
    rows, res, k = git(cwd, *a, "--", *specs) if specs else git(cwd, *a), [], 0
    while k < len(rows):
        xy, path = rows[k][:2], rows[k][3:]
        k += 2 if xy[0] in "RC" else 1  # 이름 바꿈은 다음 칸에 이전 이름이 온다
        if xy[1] not in " D":
            res.append(path)
    return res


def check_add(cwd, args, dynamic) -> list:
    flags = [a for a in args if a.startswith("-") and a != "--"]
    specs = [a for a in args if not a.startswith("-")]
    plain = [a for a in specs if not a.startswith(EXCLUDE)]
    short = "".join(f[1:] for f in flags if not f.startswith("--"))
    whole = "A" in short or "u" in short or "--all" in flags or "--update" in flags
    hits = [a for a in plain if is_blocked(a)]
    if plain or whole or dynamic:
        # 모르는 변수가 경로에 있으면 어떤 파일인지 알 수 없으므로 폴더 전체를 본다
        hits += [f for f in pending(cwd, [] if dynamic else specs, tracked="u" in short or "--update" in flags,
                                    ignored="f" in short or "--force" in flags) if is_blocked(f)]
    return hits


def check_commit(cwd, args) -> list:
    hits, k, whole, specs = [f for f in staged(cwd) if is_blocked(f)], 0, False, []
    valued = {"--message", "--file", "--author", "--date", "--template", "--reuse-message",
              "--reedit-message", "--fixup", "--squash", "--trailer", "--cleanup"}
    while k < len(args):
        a = args[k]
        if a == "--":
            specs += args[k + 1:]
            break
        if a == "--all":
            whole = True
        elif a in valued:
            k += 1
        elif a.startswith("-") and not a.startswith("--"):
            for n, ch in enumerate(a[1:]):
                whole = whole or ch == "a"
                if ch in "mFCct":  # 뒤에 값이 오는 짧은 인자
                    k += 1 if n == len(a) - 2 else 0
                    break
        elif not a.startswith("-"):
            specs.append(a)
        k += 1
    if whole or specs:
        hits += [f for f in pending(cwd, [] if whole else specs, tracked=True) if is_blocked(f)]
    return hits


def check_push(cwd) -> list:
    sent = []
    if git(cwd, "rev-parse", "--verify", "-q", "@{u}"):
        sent = git(cwd, "log", "--format=", "--name-only", "-z", "--diff-filter=d", "@{u}..HEAD")
    return [f for f in staged(cwd) if is_blocked(f)] + \
           [f.strip("\n") for f in sent if is_blocked(f.strip("\n"), SOURCE_PATTERNS)]


def scan(cmd: str, start) -> list:
    env = {k: [v] for k, v in os.environ.items()}
    cwds, stack, hits = [start], [], []
    for seg in split(cmd):
        if seg == "(":
            stack.append(cwds)
            continue
        if seg == ")":
            cwds = stack.pop() if stack else cwds
            continue
        w = list(seg)
        if w[0][0] == "for" and len(w) > 3 and w[2][0] == "in":
            env[w[1][0]] = [v for x in w[3:] for v in expand(x, env)]
            continue
        dynamic = any(x[0] == "xargs" for x in w)
        while w and (w[0][0] in WRAPPERS or re.fullmatch(r"-\S*|\d+[smh]?", w[0][0])
                     or re.match(r"[A-Za-z_]\w*=", w[0][0])):
            if "=" in w[0][0] and not w[0][0].startswith("-"):  # 변수에 넣기
                name, val = w[0][0].split("=", 1)
                env[name] = expand((val, w[0][1]), env)
            w = w[1:]
        if not w:
            continue
        head = w[0][0]
        if head in ("cd", "pushd"):
            to = [x for x in w[1:] if x[0] not in ("--", "-P", "-L")]
            dirs = expand(to[0], env) if to else [os.path.expanduser("~")]
            cwds = [os.path.normpath(os.path.join(c or ".", d)) if d else c for c in cwds for d in dirs][:12]
            continue
        if os.path.basename(head) != "git":
            continue
        w, here = w[1:], cwds
        while w and w[0][0].startswith("-"):  # git 앞쪽 인자
            opt = w[0][0]
            if opt == "-C" and len(w) > 1:
                here = [os.path.normpath(os.path.join(c or ".", d)) if d else c
                        for c in here for d in expand(w[1], env)][:12]
            w = w[2 if opt in ("-C", "-c", "--git-dir", "--work-tree", "--namespace") else 1:]
        if not w or w[0][0] not in ("add", "stage", "commit", "push"):
            continue
        sub, args = w[0][0], []
        for x in w[1:]:
            if re.match(r"\d*[<>]", x[0]):
                break  # 출력 돌리기부터는 git 인자가 아님
            for v in expand(x, env):
                if v is None:
                    dynamic = True
                else:
                    args.append(v)
        for c in dict.fromkeys(here):
            hits += check_add(c, args, dynamic) if sub in ("add", "stage") else \
                check_commit(c, args) if sub == "commit" else check_push(c)
    return hits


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
    try:
        hits = scan(cmd, data.get("cwd"))
    except Exception:
        return 0  # 명령을 나누지 못하면 막지 않는다(주요 원천은 .gitignore가 막음)
    if hits:
        uniq = sorted(set(hits))
        sys.stderr.write(
            "[kaa-report 보안 가드] 원천 엑셀 또는 개인정보 해시 파일은 저장소에 올릴 수 없습니다.\n"
            + "\n".join(f"  - {h}" for h in uniq[:20])
            + (f"\n  … 모두 {len(uniq)}개" if len(uniq) > 20 else "")
            + "\n해결: 이미 스테이징했으면 `git restore --staged <파일>`로 빼고, 올릴 파일 이름을 직접 적거나 "
              "`git add -A . ':!일보/run18/new'`처럼 제외 지정으로 다시 올리십시오.\n"
              "저장소에 두기로 정한 엑셀이면 이 훅의 ALLOW_PATTERNS에 그 파일만 더하십시오.\n"
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
