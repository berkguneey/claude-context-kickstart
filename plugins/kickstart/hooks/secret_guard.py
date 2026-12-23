#!/usr/bin/env python3
"""PreToolUse guard: keep secrets out of tracked files, commits and the model's context.

Claude Code runs this before Write, Edit, MultiEdit, NotebookEdit, Read, Grep and Bash calls and
passes the call as JSON on stdin. Exit code 2 blocks the call and shows stderr to Claude; any
other exit code lets it through. Scope and reasons: ADR 0013 and ADR 0015.

What it blocks
  - Writing text that looks like a secret into a file that git does not ignore.
  - Reading secret files (.env, .envrc, private keys, key stores, credential files), and reading
    config files (application*.yml, secrets*.yml, *.tfvars, settings.xml, shell rc files) that hold
    a secret. Names only.
  - Grep that names a secret file. Commands that name one, unless the command cannot read it.
  - Printing named secret variables (`printenv TOKEN`, `echo $API_TOKEN`) or the whole environment.
  - git add of secret files or of content that holds a secret, and git commit of such content.
  - Passing a secret on a command line, where it lands in the transcript and shell history.

Design limits, on purpose
  - Only high-confidence patterns are blocked, so a block means something. A public
    Supabase anon key is allowed; a service_role key is not.
  - Local only: no network, no writes except an optional audit log and a per-session marker.
    It runs `git check-ignore`, `git status`, `git diff` and `git add --dry-run`, never
    anything the command or a repository config names (fsmonitor is pinned off).
  - Fail open: unparseable input or an internal error never blocks work, but it is announced
    once per session so the user knows the call was not checked.
  - It is a seat belt, not a vault. A shell can read a file in ways no simple parser predicts,
    a secret split across calls is not seen, and Glob lists names only. Secret scanning on the
    remote is still needed.
  - KICKSTART_SECRET_GUARD=off switches it off. KICKSTART_GUARD_LOG=<path> appends one JSON line
    per block or error (time, tool, rule, file name, decision; never the value or the command).
"""
from __future__ import annotations

import base64
import fnmatch
import hashlib
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone

if os.environ.get("KICKSTART_SECRET_GUARD", "").lower() in ("off", "0", "false", "no"):
    sys.exit(0)

# --------------------------------------------------------------------------
# What a secret looks like (high confidence only)
# --------------------------------------------------------------------------

# Token formats. Sources for the vendor prefixes, checked 2026-12-01:
#  - GitLab `glpat-`: GitLab docs, "Token overview" (the prefix is configurable on self-managed
#    instances, so a custom prefix is not seen).
#  - npm `npm_`: GitHub blog, "Announcing npm's new access token format" (2021); the length is not
#    stated there, so the match is deliberately loose.
#  - Atlassian `ATATT3`: secondary sources only (secret-scanner documentation); Atlassian publishes
#    no format specification and one source shows a variant, so only this prefix is matched.
#  - Azure `AccountKey=`: Microsoft Learn, "Configure Azure Storage connection strings".
#  - Bitbucket `BBDC-` was NOT found in any vendor documentation, so it is not matched.
PATTERNS = [
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY")),
    ("AWS access key id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{50,}\b")),
    ("GitLab token", re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}")),
    ("npm token", re.compile(r"\bnpm_[A-Za-z0-9]{30,}\b")),
    ("Atlassian API token", re.compile(r"\bATATT3[A-Za-z0-9_=-]{30,}")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("Stripe live key", re.compile(r"\b(?:sk|rk)_live_[A-Za-z0-9]{16,}")),
    ("Stripe webhook secret", re.compile(r"\bwhsec_[A-Za-z0-9]{20,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("API key (sk- style)", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{32,}")),
    ("Supabase secret key", re.compile(r"\bsb_secret_[A-Za-z0-9_-]{16,}")),
]
JWT = re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.(eyJ[A-Za-z0-9_-]{8,})\.[A-Za-z0-9_-]{8,}")
# scheme://user:password@host for databases, brokers, directories and plain http(s); `jdbc:` is optional.
URL_CRED = re.compile(r"\b(?:jdbc:)?(?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|rediss?|amqps?|https?|ldaps?|ftps?|sftp)"
                      r"://[^\s:@/]+:([^\s@/'\"]{6,})@")
ORACLE_JDBC = re.compile(r"\bjdbc:oracle:thin:[^\s/@:'\"]+/([^\s@'\"]{4,})@")
CONN_STRING_PASSWORD = re.compile(r"(?i);\s*(?:password|pwd)\s*=\s*([^;\s'\"]{4,})")
BEARER = re.compile(r"(?i)authorization:\s*bearer\s+([A-Za-z0-9._~+/=-]{20,})")
CURL_USER = re.compile(r"(?:\s-u|\s--user)[\s=]+['\"]?[^\s:'\"]+:([^\s'\"$]{3,})")
AZURE_KEY = re.compile(r"AccountKey=([A-Za-z0-9+/]{40,}={0,2})")
AZURITE_KEY = ("Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==")  # public emulator key
# A name that suggests a secret. `auth` alone is not enough ($AUTHOR); it needs a secret-like partner.
SECRET_NAME = re.compile(r"(?i)token|secret|passw(?:or)?d|passwd|pwd|api[_-]?key|apikey|private[_-]?key|credential|auth[_-]?(?:key|token|secret|header)")
# Names that contain a secret word and are not secrets: the working directory, LLM token limits,
# tokenizers and Kubernetes `secretName`. GitHub workflow keys are benign only with their keywords.
NOT_SECRET_NAME = re.compile(r"(?i)^(?:old)?pwd$|(?:^|[._-])max[-_]?(?:\w+[-_])?tokens$|tokeni[sz]er|(?:^|[._-])secret[-_]?name$"
                             r"|(?:^|[._-])tokens?[-_](?:count|limit|usage|budget|used|remaining|total)$")
WORKFLOW_KEYWORDS = {"read", "write", "inherit"}
KV_LINE = re.compile(r"^\s*([A-Za-z0-9_.\[\]-]+)\s*[:=]\s*(.+?)\s*$")
XML_SECRET = re.compile(r"(?i)<(?:password|passphrase|secret|token)>\s*([^<\s][^<]*?)\s*</")
SHELL_EXPORT = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)=(.+?)\s*$")
CONFIG_EXT = (".properties", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".conf", ".env", ".tfvars")
# Settings that describe a secret without holding one. The number and URL forms are exempt only when
# the value fits, and a `..._url` can itself be a credential (webhooks), so only token and auth endpoints pass.
NUMBER_SETTING = re.compile(r"(?i)(?:ttl|length|timeout|expiry|expiration|expires[-_.]?in)(?:[-_.]?(?:seconds|minutes|hours|days|ms))?$")
DURATION = re.compile(r"^\d+\s*(?:ms|s|m|h|d)?$")
PLACE_SETTING = re.compile(r"(?i)(?:file|path|dir)$|(?:token|auth\w*|jwks?)[-_.]?(?:url|uri|endpoint)$")
# Whole-token placeholder shapes only. A substring test ("contains password") would let a real
# password such as "MyPassword123x" through.
PLACEHOLDER = re.compile(
    r"(?i)^(?:\[[^\]]*\]|<[^>]*>|\$\{[^}]*\}|\{\{[^}]*\}\}|\$[A-Z_]+|%[A-Za-z_]+%|\*+|x{3,}|\.{3,}|ENC\(.*\)"
    r"|(?:your|my)[-_ ]?(?:db[-_ ]?)?(?:password|passwd|pass)|password|passwd|changeme|change[-_]me|placeholder"
    r"|null|none|true|false|required|postgres|guest|example)$")  # the last three are public image defaults
# An ALL_CAPS name is a reference to an environment variable, not a value. Case-sensitive on purpose
# (the placeholder pattern above is case-insensitive and would swallow every short password).
# It needs an underscore (DB_PASSWORD): a bare all-caps value such as ABCD1234 is a password, not a name.
ENV_NAME = re.compile(r"^[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+$")

SECRET_FILE = re.compile(
    r"(?i)(?:^\.env(?:\..+)?$|\.pem$|\.key$|\.p12$|\.pfx$|\.jks$|\.keystore$|\.p8$|\.ovpn$|^id_(?:rsa|dsa|ecdsa|ed25519)$|"
    r"^credentials(?:\..+)?\.json$|^service[-_]account.*\.json$|^\.netrc$|^\.npmrc$|^\.pgpass$|^\.envrc$|^\.git-credentials$|"
    # Named environments only: `process.env` and `app.env` are code, not files.
    r"^(?:prod|production|dev|development|staging|stage|local|live|docker|secrets?)\.env$)"
)
SECRET_PATH = re.compile(r"(?i)(?:^|/)\.aws/credentials$")
# Names a shell glob such as `.e*` or `id_r?` could expand to.
GLOB_TARGETS = (".env", ".env.local", ".env.production", ".envrc", ".npmrc", ".netrc", ".pgpass",
                ".git-credentials", "id_rsa", "id_ed25519", "id_ecdsa", "credentials.json")
SAFE_ENV = re.compile(r"(?i)\.(?:example|sample|template|dist)$")
# Config files that are read freely unless they hold a secret (the hook looks inside).
CONFIG_FILE = re.compile(r"(?i)^(?:application[-\w.]*\.(?:ya?ml|properties)|secrets?[-\w.]*\.ya?ml|[-\w.]*\.tfvars|settings[-\w.]*\.xml|\.zshrc|\.bashrc|\.profile|\.bash_profile|\.zprofile)$")
MAX_SCAN_BYTES = 1_000_000
TIME_LIMIT = 12  # hooks.json cuts the hook off at 15 and then lets the call through without a word
# Commands that mention a file without being able to show its content. Anything else that names
# a secret file is blocked: a denylist of readers misses every command nobody thought of.
NON_READING = {"ls", "stat", "test", "[", "[[", "touch", "chmod", "chown", "chgrp", "rm", "mv", "mkdir", "rmdir",
               "echo", "printf", "file", "basename", "dirname", "realpath", "readlink", "which", "true", "false"}
WRAPPERS = {"env", "sudo", "doas", "nice", "command", "time", "exec", "nohup", "xargs", "stdbuf", "timeout", "builtin", "ionice"}
READERS = {"cat", "less", "more", "head", "tail", "bat", "nl", "tac", "grep", "egrep", "rg", "sed",
           "awk", "strings", "xxd", "od", "hexdump", "base64", "source", ".", "cp", "scp", "curl"}
INTERPRETERS = {"python", "python3", "node", "ruby", "perl", "sh", "bash", "zsh", "eval", "php"}
GIT_READ_SUBS = {"diff", "show", "log", "blame", "grep", "cat-file", "stash", "archive", "format-patch", "annotate", "whatchanged"}


def mask(text: str) -> str:
    return text[:4] + "..." if len(text) > 8 else "..."


def is_placeholder(value: str) -> bool:
    v = value.strip().strip("'\"")
    return not v or bool(PLACEHOLDER.match(v)) or bool(ENV_NAME.match(v)) or v.startswith(("$", "${", "<", "{{", "%"))


def name_is_secret(name: str) -> bool:
    return bool(SECRET_NAME.search(name)) and not NOT_SECRET_NAME.search(name)


def is_secret_setting(name: str, value: str) -> bool:
    if not name_is_secret(name) or is_placeholder(value):
        return False
    bare = value.strip().strip("'\"")
    if (NUMBER_SETTING.search(name) and DURATION.match(bare)) or PLACE_SETTING.search(name):
        return False
    return not (name.lower() in ("id-token", "secrets") and value.strip().strip("'\"").lower() in WORKFLOW_KEYWORDS)


def find_secrets(text: str, path: str = "", command: bool = False) -> list[str]:
    """Rule labels that match `text`. `path` enables the config-file rules, `command` the
    command-line rules. Labels only: the matched value is never returned or logged."""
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
    if any(not is_placeholder(m.group(1)) for m in URL_CRED.finditer(text)):
        found.append("URL with a password")
    if any(not is_placeholder(m.group(1)) for m in ORACLE_JDBC.finditer(text)):
        found.append("Oracle JDBC credentials")
    if any(not is_placeholder(m.group(1)) for m in CONN_STRING_PASSWORD.finditer(text)):
        found.append("password in a connection string")
    if any(not is_placeholder(m.group(1)) for m in BEARER.finditer(text)):
        found.append("bearer token")
    if any(m.group(1) != AZURITE_KEY for m in AZURE_KEY.finditer(text)):
        found.append("Azure storage account key")
    if command and any(not is_placeholder(m.group(1)) for m in CURL_USER.finditer(text)):
        found.append("curl -u password")
    base = os.path.basename(path.replace("\\", "/")).lower()
    if base.endswith(CONFIG_EXT) or CONFIG_FILE.match(os.path.basename(path)):
        for line in text.splitlines():
            m = KV_LINE.match(line)
            if m and is_secret_setting(m.group(1), m.group(2)):
                found.append("secret value in a config file")
                break
    if base.endswith(".xml") and any(not is_placeholder(m.group(1)) for m in XML_SECRET.finditer(text)):
        found.append("secret value in an XML file")
    if base in (".zshrc", ".bashrc", ".profile", ".bash_profile", ".zprofile"):
        for line in text.splitlines():
            m = SHELL_EXPORT.match(line)
            if m and SECRET_NAME.search(m.group(1)) and not is_placeholder(m.group(2)):
                found.append("exported secret in a shell profile")
                break
    return sorted(set(found))


def secret_line(text: str, path: str) -> tuple[str, int] | None:
    """First (rule label, 1-based line) in a config file, for a message that never shows the value."""
    for number, line in enumerate(text.splitlines(), 1):
        labels = find_secrets(line, path)
        if labels:
            return labels[0], number
    return None


def is_secret_file(path: str) -> bool:
    normal = path.replace("\\", "/")
    base = os.path.basename(normal)
    return bool(SECRET_PATH.search(normal) or SECRET_FILE.search(base)) and not SAFE_ENV.search(base)


def glob_may_expand_to_secret(token: str) -> bool:
    """A shell word such as `.e*` or `id_r?`. It needs two literal characters in front, so that `*`
    and `.*` in ordinary commands and regular expressions are left alone."""
    base = token.replace("\\", "/").rsplit("/", 1)[-1]
    wild = re.search(r"[*?\[]", base)
    return bool(wild and wild.start() >= 2) and any(fnmatch.fnmatchcase(name, base) for name in GLOB_TARGETS)


class TooComplex(Exception):
    """A glob with more alternatives than the guard will enumerate: treated as naming a secret file."""


MAX_VARIANTS = 256


def expand_braces(pattern: str, depth: int = 0) -> list[str]:
    m = re.search(r"\{([^{}]*)\}", pattern)
    if not m:
        return [pattern]
    if depth > 6:
        raise TooComplex
    out: list[str] = []
    for alt in m.group(1).split(","):
        out += expand_braces(pattern[:m.start()] + alt + pattern[m.end():], depth + 1)
        if len(out) > MAX_VARIANTS:
            raise TooComplex
    return out


CLASS_PROBES = "abcdefghijklmnopqrstuvwxyz0123456789._-"


def class_members(spec: str) -> list[str]:
    """Characters a `[...]` class can match. A negated class matches everything else, so it is
    enumerated against a set of probe characters."""
    negated = spec.startswith(("^", "!"))
    body = spec[1:] if negated else spec
    members: list[str] = []
    i = 0
    while i < len(body):
        if i + 2 < len(body) and body[i + 1] == "-":
            members += [chr(c) for c in range(ord(body[i]), min(ord(body[i + 2]), ord(body[i]) + 64) + 1)]
            i += 3
        else:
            members.append(body[i])
            i += 1
    if negated:
        return [c for c in CLASS_PROBES if c not in members]
    return members or [""]


def expand_classes(base: str) -> list[str]:
    variants = [base]
    while True:
        nxt: list[str] = []
        changed = False
        for v in variants:
            m = re.search(r"\[([^\]]+)\]", v)
            if m:
                changed = True
                nxt += [v[:m.start()] + c + v[m.end():] for c in class_members(m.group(1))]
            else:
                nxt.append(v)
        variants = nxt
        if len(variants) > MAX_VARIANTS:
            raise TooComplex
        if not changed:
            return variants


# Characters that occur in secret file names. A `*` stands for nothing or one of them, a `?` for one of them:
# multi-character completions (`.e*` for `.env`) are not enumerated, which is a documented limit.
WILD_PROBES = sorted(set(".envpmkyj12_-dsacrtilwohgfbu0"))
MAX_WILD_VARIANTS = 5000


def expand_wildcards(variants: list[str]) -> list[str]:
    for wild, options in (("*", [""] + WILD_PROBES), ("?", WILD_PROBES)):
        while any(wild in v for v in variants):
            nxt: list[str] = []
            for v in variants:
                i = v.find(wild)
                nxt += [v[:i] + o + v[i + 1:] for o in options] if i >= 0 else [v]
            variants = nxt
            if len(variants) > MAX_WILD_VARIANTS:
                raise TooComplex
    return variants


def glob_names_secret_file(pattern: str) -> bool:
    """A glob such as `**/.env*`, `*.pem`, `.en?`, `.e*v`, `.en[v]` or `*.{pem,key}` names secret files;
    `*`, `*.py` and `*.json` do not. A glob too complex to enumerate counts as naming one (fail closed)."""
    try:
        for candidate in expand_braces(pattern.replace("\\", "/")):
            base = candidate.split("/")[-1]
            for plain in expand_wildcards(expand_classes(base)):
                if is_secret_file(plain):
                    return True
    except TooComplex:
        return True
    return False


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


def nearest_dir(path: str) -> str:
    d = os.path.dirname(path) or "."
    while d and not os.path.isdir(d):
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    return d or "."


def repo_state(path: str) -> bool | None:
    """True: inside a git work tree. False: provably not. None: could not tell."""
    r = git(nearest_dir(path), "rev-parse", "--is-inside-work-tree")
    if r is None:
        return None
    return r.returncode == 0 and r.stdout.strip() == "true"


def ignored(path: str) -> bool | None:
    """True: git ignores it. False: it does not. None: could not tell."""
    r = git(nearest_dir(path), "check-ignore", "-q", "--", path)
    if r is None or r.returncode not in (0, 1):
        return None
    return r.returncode == 0


# --------------------------------------------------------------------------
# Audit log and fail-open notice
# --------------------------------------------------------------------------

CURRENT = {"tool": "", "session": ""}


def audit(rule: str, target: str, decision: str) -> None:
    path = os.environ.get("KICKSTART_GUARD_LOG")
    if not path:
        return
    try:  # a log problem must never change the decision
        row = {"ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "tool": CURRENT["tool"],
               "rule": rule, "file": os.path.basename(str(target)) if target else "", "decision": decision}
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
    except Exception:  # noqa: BLE001
        pass


def notify_once(message: str) -> None:
    """Fail open, but visibly: one systemMessage per session."""
    audit("internal error", "", "not checked")
    try:
        key = hashlib.sha1((CURRENT["session"] or "unknown").encode()).hexdigest()[:16]
        marker = os.path.join(tempfile.gettempdir(), f"kickstart-guard-{key}")
        os.close(os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    except FileExistsError:
        return
    except Exception:  # noqa: BLE001 - cannot track the session: say it every time rather than never
        pass
    print(json.dumps({"systemMessage": message}))


# --------------------------------------------------------------------------
# Rules
# --------------------------------------------------------------------------

def block(rule: str, msg: str, target: str = "") -> None:
    audit(rule, target, "blocked")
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
    path = inp.get("file_path") or inp.get("notebook_path") or ""
    # Scan every string value (content, new_string, edits[], notebook new_source, ...) so that a
    # change to a tool's input schema cannot silently disable the guard. Paths and the text being
    # removed are skipped: deleting a secret must stay possible.
    labels = find_secrets("\n".join(strings_of(inp)), path)
    if not labels:
        return
    if is_secret_file(path):
        state = repo_state(path)
        if state is False:
            return  # not in any repository: a local secrets file is where the value belongs
        if state and ignored(path):
            return  # git ignores it
        # Inside a repository that does not ignore it, or the check could not be made: fail closed.
    block(labels[0], f"this content looks like a secret ({', '.join(labels)}) and {os.path.basename(path) or 'the file'} "
          "is not a git-ignored secrets file.", path)


def check_read(inp: dict, cwd: str) -> None:
    path = inp.get("file_path", "")
    if is_secret_file(path):
        block("secret file", f"{os.path.basename(path)} holds secrets and is not read. Ask for the variable NAMES, never the "
              "values, or read .env.example.", path)
    if CONFIG_FILE.match(os.path.basename(path)):
        full = path if os.path.isabs(path) else os.path.join(cwd, path)
        if os.path.isfile(full) and os.path.getsize(full) <= MAX_SCAN_BYTES:
            hit = secret_line(open(full, encoding="utf-8", errors="replace").read(), full)
            if hit:
                block(hit[0], f"{os.path.basename(path)} holds a secret ({hit[0]}, line {hit[1]}) and is not read. "
                      "Ask for the setting NAMES, or set KICKSTART_SECRET_GUARD=off if it is a fake fixture.", path)


def check_grep(inp: dict) -> None:
    path, glob = str(inp.get("path") or ""), str(inp.get("glob") or "")
    if is_secret_file(path) or (glob and glob_names_secret_file(glob)):
        block("secret file", "Grep on a secret file would show its values. Search the variable NAMES in .env.example, "
              "or a source folder instead.", path or glob)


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
    """Words, and the pieces inside quotes, parentheses or `rev:path`, that name a secret file."""
    pieces = []
    for w in words:
        pieces += [p for p in re.split(r"[\s'\"(),=<>:]+", w) if p]
    return [p for p in pieces if is_secret_file(p) or glob_may_expand_to_secret(p)]


def effective_command(words: list[str]) -> tuple[str, list[str]]:
    """Skip VAR=value prefixes and wrapper commands (sudo, env, nice, ...) to find the real command."""
    i = 0
    while i < len(words):
        w = words[i]
        base = os.path.basename(w)
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", w) or w.startswith("-") or base in WRAPPERS:
            i += 1
            continue
        return base, words[i:]
    return "", []


def check_variables(words: list[str], raw_part: str) -> None:
    """Named secret variables and whole-environment dumps (WP5.1)."""
    head, rest = effective_command(words)
    args = [a for a in rest[1:]]
    names = [a for a in args if not a.startswith("-")]
    if head == "printenv":
        if not names or any(name_is_secret(n) for n in names):
            block("environment dump", "printenv would show secret values. Print one named, non-secret variable instead.")
    elif os.path.basename(words[0]) == "env" and all(a.startswith("-") or "=" in a for a in words[1:]):
        block("environment dump", "dumping the whole environment exposes every secret in it. Print one named, non-secret variable instead.")
    elif head in ("set", "export", "declare", "typeset", "compgen"):
        dump = (head == "set" and not args) or (head == "export" and (not args or args == ["-p"])) \
            or (head in ("declare", "typeset") and (all(a.startswith("-") for a in args) and any(a in ("-x", "-p", "-xp", "-px") for a in args) or
                                                    ("-p" in args and any(name_is_secret(n) for n in names))))
        if dump:
            block("environment dump", f"`{head}` would print variables, secrets included. Print one named, non-secret variable instead.")
    elif head in ("echo", "printf", "print"):
        for m in re.finditer(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)", raw_part):
            if name_is_secret(m.group(1)):
                block("named secret variable", f"printing ${m.group(1)} would put its value in the transcript.")


GIT_ADD_FLAGS = {"-A", "--all", "-u", "--update", "-f", "--force", "-N", "--intent-to-add", "--no-all",
                 "--ignore-removal", "--no-ignore-removal", "--renormalize", "--sparse", "-v", "--verbose", "-n",
                 "--dry-run", "--ignore-errors", "--ignore-missing", "--refresh", "--no-warn-embedded-repo", "--"}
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


def repo_selecting(globals_: list[str]) -> list[str]:
    """Only the global options that choose the repository: `-c`, `--exec-path` and `--config-env` can
    make git run a program of the command's choosing, and this runs before the user approves."""
    fwd, i = [], 0
    while i < len(globals_):
        name = globals_[i].partition("=")[0]
        has_value = "=" in globals_[i]
        if name in ("-C", "--git-dir", "--work-tree"):
            fwd += [globals_[i]] if has_value else globals_[i:i + 2]
        i += 1 if has_value or name not in GIT_VALUE_OPTS else 2
    return fwd


MAX_SCAN_FILES = 500  # per git call
SCAN_SECONDS = 8  # the hook itself is cut off at 15
COMMIT_VALUE_OPTS = {"-m", "-F", "-C", "-c", "-t", "--message", "--file", "--author", "--date", "--template",
                     "--reuse-message", "--reedit-message", "--fixup", "--squash", "--trailer", "--cleanup"}


def block_secret_lines(diff: str, action: str) -> None:
    added = "\n".join(ln[1:] for ln in diff.splitlines() if ln.startswith("+") and not ln.startswith("+++"))
    labels = find_secrets(added)
    if labels:
        block(labels[0], f"{action} would add something that looks like a secret ({', '.join(labels)}). Remove it, rotate the "
              "value if it was ever real, and try again.")


def check_staging(cwd: str, fwd: list[str], paths: list[str]) -> None:
    """Scan what `git add` is about to stage: changes to tracked files and whole new files."""
    top = git(cwd, *fwd, "rev-parse", "--show-toplevel")
    if not top or top.returncode != 0 or not paths:
        return
    deadline = time.monotonic() + SCAN_SECONDS
    for start in range(0, len(paths), MAX_SCAN_FILES):
        if time.monotonic() > deadline:
            audit("scan time limit", "", "not checked")
            print(json.dumps({"systemMessage": f"secret guard: {len(paths) - start} files in this `git add` were not checked "
                                               "(time limit). Add them in smaller groups to have them checked."}))
            return
        specs = [f":(top,literal){p}" for p in paths[start:start + MAX_SCAN_FILES]]
        diff = git(cwd, *fwd, "diff", "-U0", "--no-ext-diff", "--no-textconv", "--", *specs)
        if diff and diff.returncode == 0:
            block_secret_lines(diff.stdout, "`git add`")
        new = git(cwd, *fwd, "ls-files", "-z", "--others", "--exclude-standard", "--full-name", "--", *specs)
        for name in (new.stdout.split("\0") if new and new.returncode == 0 else []):
            full = os.path.join(top.stdout.strip(), name)
            if name and os.path.isfile(full) and not os.path.islink(full) and os.path.getsize(full) <= MAX_SCAN_BYTES:
                labels = find_secrets(open(full, encoding="utf-8", errors="replace").read())
                if labels:
                    block(labels[0], f"`git add` would stage {name}, which looks like it holds a secret ({', '.join(labels)}).", name)


def commit_paths(rest: list[str]) -> list[str]:
    """Paths named on `git commit`: their working-tree content is committed without being staged."""
    paths, i = [], 0
    while i < len(rest):
        a = rest[i]
        if a == "--":
            return paths + rest[i + 1:]
        if a.startswith("-"):
            takes_value = a in COMMIT_VALUE_OPTS or (not a.startswith("--") and a[-1] in "mFCct")
            i += 2 if takes_value else 1
            continue
        paths.append(a)
        i += 1
    return paths


def check_git(args: list[str], cwd: str) -> None:
    cwd0 = cwd
    sub, rest, cwd, globals_ = git_subcommand(args, cwd)
    if not sub:  # cannot tell: fail closed on the two commands that matter
        sub = "add" if "add" in args else "commit" if "commit" in args else ""
        rest, globals_ = args, []
    fwd = repo_selecting(globals_)
    if sub in GIT_READ_SUBS and secret_file_tokens(rest):
        block("secret file", f"git {sub} would show the content of a secret file. Ask for the variable NAMES, never the values.")
    if sub == "add":
        paths = [a for a in rest if not a.startswith("-")]
        force = any(a in ("-f", "--force") for a in rest)
        for p in paths:
            if is_secret_file(p) and (force or not ignored(os.path.join(cwd, p))):
                block("secret file", f"{p} is a secret file and would be staged. Add it to .gitignore instead.", p)
        if any(g == "-c" or g.startswith(("--exec-path", "--config-env", "--super-prefix")) for g in globals_):
            block("unsafe git option", "`git add` with -c, --exec-path or --config-env cannot be checked safely. Set the option in "
                  "your git config instead, or add the files without it.")
        # An option the guard does not know (--pathspec-from-file, ...) could stage files that its own
        # dry-run would not see, so the form cannot be checked: fail closed.
        unknown = [a for a in rest if a.startswith("-") and a not in GIT_ADD_FLAGS and not a.startswith("--chmod=")
                   and a not in ("-i", "--interactive", "-p", "--patch", "-e", "--edit")]
        if unknown:
            block("unsafe git option", f"`git add` with {unknown[0]} cannot be checked safely. Pass the paths on the command line instead.")
        flags = [a for a in rest if not a.startswith("--chmod=")]
        if not any(a in ("-i", "--interactive", "-p", "--patch", "-e", "--edit") for a in rest):
            # Ask git what this exact command would stage; unquoted names so that unusual file names
            # are not hidden behind C-style escapes.
            r = git(cwd0, "-c", "core.quotePath=false", *fwd, "add", "--dry-run", *flags)
            if r and r.returncode == 0:
                staged = [re.sub(r"^(?:add|remove) '(.*)'$", r"\1", ln) for ln in r.stdout.splitlines()]
                risky = [p for p in staged if is_secret_file(p)]
                if risky:
                    block("secret file", f"`git add` would stage secret files: {', '.join(risky[:5])}. Add them to .gitignore first.")
                check_staging(cwd0, fwd, staged)
    elif sub == "commit":
        views = [["diff", "--cached", "-U0", "--no-ext-diff", "--no-textconv"]]
        if any(a in ("-a", "--all") or (a.startswith("-") and not a.startswith("--") and "a" in a[1:]) for a in rest):
            views.append(["diff", "-U0", "--no-ext-diff", "--no-textconv"])
        named = commit_paths(rest)
        if named:
            views.append(["diff", "-U0", "--no-ext-diff", "--no-textconv", "HEAD", "--", *named])
        for view in views:
            r = git(cwd0, *fwd, *view)
            if r and r.returncode == 0:
                block_secret_lines(r.stdout, "the commit")
        r = git(cwd0, *fwd, "diff", "--cached", "--name-only")
        if r and r.returncode == 0:
            staged = [n for n in r.stdout.splitlines() + named if is_secret_file(n)]
            if staged:
                block("secret file", f"the commit would add secret files: {', '.join(staged[:5])}.")


# Quoted text the shell does not execute: single quotes, double quotes without $ or backticks, and
# the `"$(cat <<'EOF' ... EOF)"` form, whose quoted delimiter makes the body literal.
HEREDOC_TEXT = r"\"\$\(cat <<-?\s*'(?P<tag>\w+)'\n(?s:.*?)\n[ \t]*(?P=tag)[ \t]*\n[ \t]*\)\""
QUOTED = r"'[^']*'|\"(?:[^\"$`\\]|\\.)*\""
START = r"(?:^|[|;&(\n`])\s*"
MESSAGE_ARG = re.compile(
    "(?P<keep>" + START + r"(?:git|gh)\b(?:[^;&|\n'\"]|'[^']*'|\"[^\"]*\")*?\s(?:-a?m|--message|--body|--title)[\s=]+)"
    "(?:" + HEREDOC_TEXT + "|" + QUOTED + ")")
# The first operand of grep and jq is a pattern, or the value of -e. With -f it is a file, and stays.
SEARCH_PATTERN = re.compile(
    "(?P<keep>(?:" + START + r"|\bgit\s+|\bsudo\s+|\bxargs\s+)(?:grep|egrep|fgrep|rg|jq)"
    r"(?:\s+-(?!-?(?:regexp|file)\b)[A-Za-z0-9=_-]*(?<![ef]))*(?:\s+-[A-Za-z]*e)?\s+)"
    "(?:" + QUOTED + r"|[^\s;&|<>$`'\"-][^\s;&|<>$`'\"]*)")
# `echo .env >> .gitignore` lists a name in an ignore file. Any other target could be read back, so it is not exempt.
# Each word is matched one character or quoted string at a time: a nested `+` would backtrack without end.
SHELL_WORD = r"(?:" + QUOTED + r"|[^\s;&|<>$`'\"()])+"
ECHO_TO_FILE = re.compile(
    "(?P<keep>" + START + r"(?:echo|printf)(?:\s+-[neE]+)?\s+)" + SHELL_WORD + r"(?:[ \t]+" + SHELL_WORD + r")*[ \t]*"
    r"(?=>>?[ \t]*[^\s;&|<>$`()]*ignore[ \t]*(?:$|\n|&&|\|\||;))")
COPY = re.compile("(?P<keep>" + START + r"cp(?:\s+-[fipv]+)*\s+(?P<src>[^\s;&|<>$`*?]+)\s+)(?P<dst>[^\s;&|<>$`*?]+)"
                  r"(?=[ \t]*(?:$|[;&|\n)]))")


# Code handed to an interpreter: `item.key` there is an attribute. Only the code-expression shape is
# dropped, so a file name in a string (`'server.key'`, `cat server.key`) is still seen.
INLINE_CODE = re.compile("(?P<keep>" + START + r"(?:python3?|node|ruby|deno)(?:\s+-[A-Za-z]+)*?\s+(?:-c|-e|-p|--eval|--print)\s+)"
                         "(?P<code>" + QUOTED + ")")
ATTRIBUTE = re.compile(r"(?<=[(\[{=,])(\s*)[A-Za-z_]\w*(?:\.\w+)*\.(?:key|pem)(?=\s*(?:[)\]},;+]|==|!=|$))")
# These openssl commands write a new key without printing it (unless `-text` asks for it).
NEW_KEY = re.compile("(?P<keep>" + START + r"openssl\s+(?:genrsa|genpkey|req|ecparam)\b)(?P<args>[^;&|\n]*)")
KEY_OUTPUT = re.compile(r"(\s-(?:out|keyout)\s+)[^\s;&|<>$`'\"]+")


def quote_map(text: str) -> bytearray:
    """For each position, 1 when it is outside quotes. Inside them a `| grep` is only text, and
    rewriting after it could swallow the real command that follows the closing quote. Built once:
    asking per match made a long command quadratic."""
    free = bytearray(len(text) + 1)
    quote, i = "", 0
    while i < len(text):
        free[i] = not quote
        c = text[i]
        if c == "\\" and quote != "'":
            if i + 1 < len(text):
                free[i + 1] = not quote
            i += 2
            continue
        if quote:
            quote = "" if c == quote else quote
        elif c in "'\"":
            quote = c
        i += 1
    free[len(text)] = not quote
    return free


def rewrite(pattern: re.Pattern, command: str, replace) -> str:
    free = quote_map(command)
    return pattern.sub(lambda m: replace(m) if free[m.start()] else m.group(0), command)


def without_inert_text(command: str) -> str:
    previous = None
    while previous != command:  # a command can carry several -m messages
        previous, command = command, rewrite(MESSAGE_ARG, command, lambda m: m.group("keep") + "TEXT")
    command = rewrite(SEARCH_PATTERN, command, lambda m: m.group("keep") + "PATTERN")
    command = rewrite(ECHO_TO_FILE, command, lambda m: m.group("keep") + "TEXT ")

    def inline(m: re.Match) -> str:
        code = m.group("code")
        return m.group("keep") + code[0] + ATTRIBUTE.sub(r"\1ATTRIBUTE", code[1:-1]) + code[-1]

    def new_key(m: re.Match) -> str:
        args = m.group("args")
        if re.search(r"\s-text\b", args):
            return m.group(0)
        return m.group("keep") + KEY_OUTPUT.sub(r"\1OUTPUT", args)

    command = rewrite(INLINE_CODE, command, inline)
    command = rewrite(NEW_KEY, command, new_key)

    def copy(m: re.Match) -> str:
        source, target = m.group("src").strip("'\""), m.group("dst").strip("'\"")
        if is_secret_file(target) and not is_secret_file(source):  # filling .env from .env.example
            return m.group("keep") + "DESTINATION"
        return m.group(0)

    return rewrite(COPY, command, copy)


def check_bash(inp: dict, cwd: str) -> None:
    command = inp.get("command", "")
    labels = find_secrets(command, command=True)
    if labels:
        block(labels[0], f"the command line contains a secret ({', '.join(labels)}); it would land in the transcript and the shell history.")
    command = without_inert_text(command)
    # `< .env` reads the file whatever the command is.
    for target in re.findall(r"(?<!<)<(?!<)\s*([^\s|;&<>]+)", command):
        if is_secret_file(target.strip("'\"")):
            block("secret file", f"{os.path.basename(target)} holds secrets and is not read. Ask for the variable NAMES, never the values.")
    # Backstop for nesting the splitter cannot follow (for example $(a $(b)) ): a reader or an
    # interpreter anywhere in the command, next to a secret file name anywhere in it.
    raw_words = re.split(r"[\s'\"(),=<>;&|`$:]+", command)
    # `.` is left out: it is `source` only as a command, which the loop below sees, and a folder in `find .`.
    if any(os.path.basename(w) in (READERS - {"."}) | INTERPRETERS for w in raw_words) and secret_file_tokens(raw_words):
        block("secret file", f"{os.path.basename(secret_file_tokens(raw_words)[0])} holds secrets and is not read. "
              "Ask for the variable NAMES, never the values.")
    for part, words in zip(command_parts(command), split_commands(command)):
        if not words:
            continue
        check_variables(words, part)
        if any(os.path.basename(w) == "xargs" for w in words) and secret_file_tokens(words):
            block("secret file", "xargs would feed a secret file to a command. Ask for the variable NAMES, never the values.")
        head, rest = effective_command(words)
        if head == "git" and len(rest) > 1:
            check_git(rest[1:], cwd)
        elif head == "find" and not (re.search(r"[|`]|\$\(", command) or {"-exec", "-execdir", "-ok", "-okdir"} & set(rest)):
            continue  # on its own `find` only lists names
        elif head and head not in NON_READING:
            hits = secret_file_tokens(rest[1:] if rest else words[1:])
            if hits:
                block("secret file", f"{os.path.basename(hits[0])} holds secrets and `{head}` is not allowed to touch it. Ask for "
                      "the variable NAMES, never the values (set KICKSTART_SECRET_GUARD=off for a command that is safe).")


class OutOfTime(BaseException):
    """Not an Exception, so that no `except Exception` on the way swallows it."""


def out_of_time(*_args) -> None:
    raise OutOfTime


def main() -> None:
    try:
        data = json.load(sys.stdin)
        tool = data.get("tool_name", "")
        inp = data.get("tool_input", {}) or {}
        cwd = data.get("cwd") or os.getcwd()
        CURRENT["tool"], CURRENT["session"] = tool, str(data.get("session_id") or "")
    except Exception:  # noqa: BLE001 - never block on input we cannot read, but say so
        notify_once("secret guard error: this call was not checked (unreadable hook input)")
        return
    timer = hasattr(signal, "SIGALRM")  # not on Windows: there a slow check still ends unannounced
    if timer:
        signal.signal(signal.SIGALRM, out_of_time)
        signal.setitimer(signal.ITIMER_REAL, TIME_LIMIT)
    try:
        if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
            check_write(inp, cwd)
        elif tool == "Read":
            check_read(inp, cwd)
        elif tool == "Grep":
            check_grep(inp)
        elif tool == "Bash":
            check_bash(inp, cwd)
    except SystemExit:
        raise
    except OutOfTime:
        notify_once("secret guard: this call was not checked (checking it took too long)")
    except Exception:  # noqa: BLE001 - fail open, visibly
        notify_once("secret guard error: this call was not checked (internal error)")
    finally:
        if timer:
            signal.setitimer(signal.ITIMER_REAL, 0)


if __name__ == "__main__":
    main()
