#!/usr/bin/env python3
"""PreToolUse guard: keep secrets out of tracked files, commits and the model's context.

Claude Code runs this before Write, Edit, MultiEdit, Read and Bash calls and passes the
call as JSON on stdin. Exit code 2 blocks the call and shows stderr to Claude; any other
exit code lets it through.

What it blocks
  - Writing text that looks like a secret into a file that git does not ignore.
  - Reading secret files (.env, private keys, credential files). Names only, never values.
  - git add of secret files, and git commit of staged or modified content that holds a secret.
  - Passing a secret on a command line, where it lands in the transcript and shell history.

Design limits, on purpose
  - Only high-confidence patterns are blocked, so a block means something. A public
    Supabase anon key is allowed; a service_role key is not.
  - Local only: no network, no writes. It runs `git check-ignore`, `git status` and
    `git diff`, nothing else.
  - Fail open: unparseable input or an internal error never blocks work.
  - It is a seat belt, not a vault. Grep, Glob and other tools can still reach files, and
    a secret split across calls is not seen. Secret scanning on the remote is still needed.
  - Set KICKSTART_SECRET_GUARD=off to switch it off for a session.
"""
from __future__ import annotations

import base64
import json
import os
import re
import shlex
import subprocess
import sys

if os.environ.get("KICKSTART_SECRET_GUARD", "").lower() in ("off", "0", "false", "no"):
    sys.exit(0)

# --------------------------------------------------------------------------
# What a secret looks like (high confidence only)
# --------------------------------------------------------------------------

PATTERNS = [
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY")),
    ("AWS access key id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{50,}\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("Stripe live key", re.compile(r"\b(?:sk|rk)_live_[A-Za-z0-9]{16,}")),
    ("Stripe webhook secret", re.compile(r"\bwhsec_[A-Za-z0-9]{20,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("API key (sk- style)", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{32,}")),
    ("Supabase secret key", re.compile(r"\bsb_secret_[A-Za-z0-9_-]{16,}")),
]
JWT = re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.(eyJ[A-Za-z0-9_-]{8,})\.[A-Za-z0-9_-]{8,}")
DB_URL = re.compile(r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqps?)://[^\s:@/]+:([^\s@/'\"]{6,})@")
# Whole-token placeholder shapes only. A substring test ("contains password") would let a real
# password such as "MyPassword123x" through.
PLACEHOLDER = re.compile(
    r"(?i)^(?:\[[^\]]*\]|<[^>]*>|\$\{[^}]*\}|\{\{[^}]*\}\}|\$[A-Z_]+|\*+|x{3,}|\.{3,}"
    r"|(?:your|my)[-_ ]?(?:db[-_ ]?)?(?:password|passwd|pass)|password|passwd|changeme|change[-_]me|placeholder)$")

SECRET_FILE = re.compile(
    r"(?i)(?:^\.env(?:\..+)?$|\.pem$|\.key$|\.p12$|\.pfx$|^id_(?:rsa|dsa|ecdsa|ed25519)$|"
    r"^credentials(?:\..+)?\.json$|^service[-_]account.*\.json$|^\.netrc$|^\.npmrc$)"
)
SAFE_ENV = re.compile(r"(?i)\.(?:example|sample|template|dist)$")
READERS = {"cat", "less", "more", "head", "tail", "bat", "nl", "tac", "grep", "egrep", "rg", "sed",
           "awk", "strings", "xxd", "od", "hexdump", "base64", "source", ".", "cp", "scp", "curl"}


def mask(text: str) -> str:
    return text[:4] + "..." if len(text) > 8 else "..."


def find_secrets(text: str) -> list[str]:
    found = []
    for label, pat in PATTERNS:
        if pat.search(text):
            found.append(label)
    for m in JWT.finditer(text):
        try:
            payload = m.group(1) + "=" * (-len(m.group(1)) % 4)
            role = json.loads(base64.urlsafe_b64decode(payload)).get("role")
        except Exception:  # noqa: BLE001 - an undecodable token is not proven secret
            continue
        if role == "service_role":
            found.append("Supabase service_role key (bypasses row level security)")
    for m in DB_URL.finditer(text):
        if not PLACEHOLDER.match(m.group(1)):
            found.append("database URL with a password")
    return sorted(set(found))


def is_secret_file(path: str) -> bool:
    base = os.path.basename(path.replace("\\", "/"))
    return bool(SECRET_FILE.search(base)) and not SAFE_ENV.search(base)


# --------------------------------------------------------------------------
# git helpers (read-only)
# --------------------------------------------------------------------------

def git(cwd: str, *args: str) -> subprocess.CompletedProcess | None:
    try:
        # The hook runs before the user approves anything, so it must never run code that a
        # repository's config or the command line can name: fsmonitor is pinned off here, and
        # the diff callers pass --no-ext-diff and --no-textconv.
        return subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", cwd, *args],
                              capture_output=True, text=True, timeout=8)
    except Exception:  # noqa: BLE001
        return None


def in_repo(cwd: str) -> bool:
    r = git(cwd, "rev-parse", "--is-inside-work-tree")
    return bool(r and r.returncode == 0 and r.stdout.strip() == "true")


def ignored(path: str) -> bool:
    d = os.path.dirname(path) or "."
    while d and not os.path.isdir(d):
        d = os.path.dirname(d)
    r = git(d or ".", "check-ignore", "-q", "--", path)
    return bool(r and r.returncode == 0)


# --------------------------------------------------------------------------
# Rules
# --------------------------------------------------------------------------

def block(msg: str) -> None:
    sys.stderr.write("Secret guard (kickstart): " + msg + "\n"
                     "Never put secrets in tracked files, commits, chat or commands. Real values belong in an ignored "
                     "file such as .env.local (check that .gitignore lists it) or in the host's environment settings; "
                     "keep placeholders in tracked files. To disable this guard for the session, set "
                     "KICKSTART_SECRET_GUARD=off.\n")
    sys.exit(2)


SKIP_KEYS = {"file_path", "notebook_path", "old_string", "old_source", "path"}


def strings_of(value, key: str = "", depth: int = 0) -> list[str]:
    if key in SKIP_KEYS:
        return []
    if isinstance(value, str):
        return [value]
    if depth > 20:  # absurdly nested input: scan its JSON text instead of recursing (and failing open)
        return [json.dumps(value, default=str)]
    if isinstance(value, dict):
        return [t for k, v in value.items() for t in strings_of(v, k, depth + 1)]
    if isinstance(value, list):
        return [t for v in value for t in strings_of(v, key, depth + 1)]
    return []


def check_write(inp: dict, cwd: str) -> None:
    path = inp.get("file_path", "")
    # Scan every string value (content, new_string, edits[], notebook new_source, ...) so that a
    # change to a tool's input schema cannot silently disable the guard. Paths and the text being
    # removed are skipped: deleting a secret must stay possible.
    labels = find_secrets("\n".join(strings_of(inp)))
    if not labels:
        return
    local_secrets_file = is_secret_file(path)
    if local_secrets_file and (not in_repo(os.path.dirname(path) or cwd) or ignored(path)):
        return  # a local, git-ignored secrets file is where the value belongs
    block(f"this content looks like a secret ({', '.join(labels)}) and {os.path.basename(path) or 'the file'} "
          "is not a git-ignored secrets file.")


def check_read(inp: dict) -> None:
    path = inp.get("file_path", "")
    if is_secret_file(path):
        block(f"{os.path.basename(path)} holds secrets and is not read. Ask for the variable NAMES, never the values, "
              "or read .env.example.")


INTERPRETERS = {"python", "python3", "node", "ruby", "perl", "sh", "bash", "zsh", "eval", "php"}


def command_parts(command: str, depth: int = 0) -> list[str]:
    """Split on newlines, &&, ||, ;, | and &, and also return the bodies of $(...) and backticks."""
    parts = []
    for body in re.findall(r"\$\(([^()]*)\)|`([^`]*)`", command):
        inner = body[0] or body[1]
        if depth < 3:
            parts += command_parts(inner, depth + 1)
    parts += re.split(r"&&|\|\||[;|&\n]", command)
    return parts


def split_commands(command: str) -> list[list[str]]:
    out = []
    for part in command_parts(command):
        try:
            out.append(shlex.split(part))
        except ValueError:
            out.append(part.split())
    return out


def secret_file_tokens(words: list[str]) -> list[str]:
    """Words, and the pieces inside quotes or parentheses, that name a secret file."""
    pieces = []
    for w in words:
        pieces += [p for p in re.split(r"[\s'\"(),=<>]+", w) if p]
    return [p for p in pieces if is_secret_file(p)]


def check_bash(inp: dict, cwd: str) -> None:
    command = inp.get("command", "")
    labels = find_secrets(command)
    if labels:
        block(f"the command line contains a secret ({', '.join(labels)}); it would land in the transcript and the shell history.")
    # `< .env` reads the file whatever the command is.
    for target in re.findall(r"(?<!<)<(?!<)\s*([^\s|;&<>]+)", command):
        if is_secret_file(target.strip("'\"")):
            block(f"{os.path.basename(target)} holds secrets and is not read. Ask for the variable NAMES, never the values.")
    # Backstop for nesting the splitter cannot follow (for example $(a $(b)) ): a reader or an
    # interpreter anywhere in the command, next to a secret file name anywhere in it.
    raw_words = re.split(r"[\s'\"(),=<>;&|`$]+", command)
    if any(os.path.basename(w) in READERS | INTERPRETERS for w in raw_words) and secret_file_tokens(raw_words):
        block(f"{os.path.basename(secret_file_tokens(raw_words)[0])} holds secrets and is not read. "
              "Ask for the variable NAMES, never the values.")
    for words in split_commands(command):
        if not words:
            continue
        head = os.path.basename(words[0])
        if head in ("env", "printenv") and len(words) == 1:
            block("dumping the whole environment exposes every secret in it. Print one named, non-secret variable instead.")
        if head in READERS or head in INTERPRETERS:
            hits = secret_file_tokens(words[1:])
            if hits:
                block(f"{os.path.basename(hits[0])} holds secrets and is not read. Ask for the variable NAMES, never the values.")
        if head == "git" and len(words) > 1:
            check_git(words[1:], cwd)


GIT_VALUE_OPTS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--super-prefix"}


def git_subcommand(args: list[str], cwd: str) -> tuple[str, list[str], str, list[str]]:
    """Skip git's global options (and their values) to find the subcommand; honour -C.
    Also returns those options so the verification runs against the same repository."""
    i = 0
    while i < len(args) and args[i].startswith("-"):
        if args[i] == "-C" and i + 1 < len(args):
            cwd = os.path.join(cwd, args[i + 1])
        i += 2 if args[i] in GIT_VALUE_OPTS else 1
    return (args[i] if i < len(args) else ""), args[i + 1:], cwd, args[:i]


def check_git(args: list[str], cwd: str) -> None:
    cwd0 = cwd
    sub, rest, cwd, globals_ = git_subcommand(args, cwd)
    if not sub:  # cannot tell: fail closed on the two commands that matter
        sub = "add" if "add" in args else "commit" if "commit" in args else ""
        rest, globals_ = args, []
    if sub == "add":
        paths = [a for a in rest if not a.startswith("-")]
        force = any(a in ("-f", "--force") for a in rest)
        for p in paths:
            if is_secret_file(p) and (force or not ignored(os.path.join(cwd, p))):
                block(f"{p} is a secret file and would be staged. Add it to .gitignore instead.")
        # Ask git what this exact command would stage, so every pathspec form is covered.
        if not any(a in ("-i", "--interactive", "-p", "--patch", "-e", "--edit") for a in rest):
            # Forward only the options that choose the repository. `-c`, `--exec-path` and
            # `--config-env` can make git run a program of the command's choosing, and this
            # check runs before the user has approved the command, so they fail closed.
            if any(g == "-c" or g.startswith(("--exec-path", "--config-env", "--super-prefix")) for g in globals_):
                block("`git add` with -c, --exec-path or --config-env cannot be checked safely. Set the option in "
                      "your git config instead, or add the files without it.")
            fwd, i = [], 0
            while i < len(globals_):
                name = globals_[i].partition("=")[0]
                has_value = "=" in globals_[i]
                if name in ("-C", "--git-dir", "--work-tree"):
                    fwd += [globals_[i]] if has_value else globals_[i:i + 2]
                i += 1 if has_value or name not in GIT_VALUE_OPTS else 2
            # Unquoted names so that unusual file names are not hidden behind C-style escapes.
            r = git(cwd0, "-c", "core.quotePath=false", *fwd, "add", "--dry-run", *rest)
            if r and r.returncode == 0:
                staged = [re.sub(r"^(?:add|remove) '(.*)'$", r"\1", ln) for ln in r.stdout.splitlines()]
                risky = [p for p in staged if is_secret_file(p)]
                if risky:
                    block(f"`git add` would stage secret files: {', '.join(risky[:5])}. Add them to .gitignore first.")
    elif sub == "commit":
        views = [["diff", "--cached", "-U0", "--no-ext-diff", "--no-textconv"]]
        if any(a in ("-a", "--all") or (a.startswith("-") and not a.startswith("--") and "a" in a[1:]) for a in rest):
            views.append(["diff", "-U0", "--no-ext-diff", "--no-textconv"])
        for view in views:
            r = git(cwd, *view)
            if r and r.returncode == 0:
                added = "\n".join(ln[1:] for ln in r.stdout.splitlines() if ln.startswith("+") and not ln.startswith("+++"))
                labels = find_secrets(added)
                if labels:
                    block(f"the commit would add something that looks like a secret ({', '.join(labels)}). Remove it, rotate the "
                          "value if it was ever real, and commit again.")
        r = git(cwd, "diff", "--cached", "--name-only")
        if r and r.returncode == 0:
            staged = [n for n in r.stdout.splitlines() if is_secret_file(n)]
            if staged:
                block(f"the commit would add secret files: {', '.join(staged[:5])}.")


def main() -> None:
    try:
        data = json.load(sys.stdin)
        tool = data.get("tool_name", "")
        inp = data.get("tool_input", {}) or {}
        cwd = data.get("cwd") or os.getcwd()
    except Exception:  # noqa: BLE001 - never block on input we cannot read
        return
    try:
        if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
            check_write(inp, cwd)
        elif tool == "Read":
            check_read(inp)
        elif tool == "Bash":
            check_bash(inp, cwd)
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001 - fail open
        return


if __name__ == "__main__":
    main()
