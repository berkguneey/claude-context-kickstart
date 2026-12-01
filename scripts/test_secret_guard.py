#!/usr/bin/env python3
"""Tests for plugins/kickstart/hooks/secret_guard.py. Standard library only.

Synthetic secrets are assembled at run time so that no realistic-looking token is stored
in the repository (and secret scanners stay quiet).
"""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GUARD = Path(__file__).resolve().parent.parent / "plugins" / "kickstart" / "hooks" / "secret_guard.py"


def b64(obj: dict) -> str:
    return base64.urlsafe_b64encode(json.dumps(obj).encode()).decode().rstrip("=")


def jwt(role: str) -> str:
    return ".".join([b64({"alg": "HS256", "typ": "JWT"}), b64({"role": role, "iss": "supabase"}), "s" * 20])


GITHUB_TOKEN = "gh" + "p_" + "a1B2c3D4" * 5
AWS_KEY = "AK" + "IA" + "ABCDEFGHIJKLMNOP"
STRIPE_KEY = "sk" + "_live_" + "A1b2C3d4E5f6G7h8I9j0"
DB_URL = "postgres" + "://app:" + "Zq8vL2mXp0Rt" + "@db.example.invalid:5432/app"
PLACEHOLDER_URL = "postgres" + "://app:" + "[YOUR-PASSWORD]" + "@db.example.invalid:5432/app"

failures = 0
failed: list[str] = []


def run(tool: str, tool_input: dict, cwd: str, env: dict | None = None, raw: str | None = None) -> int:
    payload = raw if raw is not None else json.dumps({"tool_name": tool, "tool_input": tool_input, "cwd": cwd})
    e = {**os.environ, **(env or {})}
    e.pop("KICKSTART_SECRET_GUARD", None) if env is None else None
    return subprocess.run([sys.executable, str(GUARD)], input=payload, capture_output=True, text=True, env=e).returncode


def expect(name: str, got: int, want: int) -> None:
    global failures
    ok = got == want
    failures += 0 if ok else 1
    if not ok:
        failed.append(name)
    print(f"{'ok  ' if ok else 'FAIL'}  {name}  (exit {got}, wanted {want})")


def sh(cwd: str, *args: str) -> None:
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


def make_repo(gitignore: str | None) -> str:
    d = tempfile.mkdtemp(prefix="guard-")
    sh(d, "git", "init", "-q")
    sh(d, "git", "config", "user.email", "t@example.invalid")
    sh(d, "git", "config", "user.name", "t")
    if gitignore is not None:
        Path(d, ".gitignore").write_text(gitignore)
    return d


def run_all() -> None:
    # ---- writing
    repo = make_repo(".env*\n!.env.example\n")
    w = lambda name, text: run("Write", {"file_path": os.path.join(repo, name), "content": text}, repo)  # noqa: E731
    expect("secret in a tracked file is blocked", w("README.md", f"token = {GITHUB_TOKEN}"), 2)
    expect("secret in a git-ignored .env.local is allowed", w(".env.local", f"GH={GITHUB_TOKEN}"), 0)
    expect("placeholders in .env.example are allowed", w(".env.example", "SUPABASE_URL=your-project-url\nKEY=\n"), 0)
    expect("AWS key in source is blocked", w("src/app.py", f'KEY = "{AWS_KEY}"'), 2)
    expect("Stripe live key in docs is blocked", w("docs/notes.md", STRIPE_KEY), 2)
    expect("database URL with a password is blocked", w("config.yml", f"url: {DB_URL}"), 2)
    expect("database URL with a placeholder password is allowed", w("config.yml", f"url: {PLACEHOLDER_URL}"), 0)
    expect("Supabase anon key (public) is allowed", w("src/client.ts", f'const key = "{jwt("anon")}"'), 0)
    expect("Supabase service_role key is blocked", w("src/client.ts", f'const key = "{jwt("service_role")}"'), 2)
    expect("Edit with a secret in new_string is blocked",
           run("Edit", {"file_path": os.path.join(repo, "a.py"), "old_string": "x", "new_string": f"t='{GITHUB_TOKEN}'"}, repo), 2)
    bare = make_repo(None)
    expect("secret into an unignored .env.local is blocked", run("Write", {"file_path": os.path.join(bare, ".env.local"), "content": f"GH={GITHUB_TOKEN}"}, bare), 2)

    # ---- reading
    expect("reading .env is blocked", run("Read", {"file_path": os.path.join(repo, ".env")}, repo), 2)
    expect("reading a private key file is blocked", run("Read", {"file_path": os.path.join(repo, "deploy.pem")}, repo), 2)
    expect("reading .env.example is allowed", run("Read", {"file_path": os.path.join(repo, ".env.example")}, repo), 0)
    expect("reading source is allowed", run("Read", {"file_path": os.path.join(repo, "src/app.py")}, repo), 0)

    # ---- bash
    b = lambda cmd, cwd=repo: run("Bash", {"command": cmd}, cwd)  # noqa: E731
    expect("cat .env is blocked", b("cat .env"), 2)
    expect("bare env dump is blocked", b("env"), 2)
    expect("secret on the command line is blocked", b(f"curl -H 'Authorization: Bearer {GITHUB_TOKEN}' https://example.invalid"), 2)
    expect("ordinary command is allowed", b("ls -la && git status"), 0)
    Path(bare, ".env").write_text(f"GH={GITHUB_TOKEN}\n")
    expect("git add -A with an unignored .env is blocked", b("git add -A", bare), 2)
    expect("git add -f .env is blocked even in an ignoring repo", b("git add -f .env", repo), 2)
    Path(repo, ".env").write_text(f"GH={GITHUB_TOKEN}\n")
    Path(repo, "ok.txt").write_text("hello\n")
    expect("git add -A is allowed when .env is ignored", b("git add -A"), 0)
    sh(repo, "git", "add", "-A")
    expect("commit of clean staged content is allowed", b("git commit -m clean"), 0)
    Path(repo, "leak.txt").write_text(f"key={GITHUB_TOKEN}\n")
    sh(repo, "git", "add", "-f", "leak.txt")
    expect("commit that adds a secret is blocked", b("git commit -m leak"), 2)

    # ---- bypass attempts found by the security review
    expect("NotebookEdit new_source with a secret is blocked",
           run("NotebookEdit", {"notebook_path": os.path.join(repo, "n.ipynb"), "new_source": f"t='{GITHUB_TOKEN}'"}, repo), 2)
    expect("a secret in an unknown input field is still scanned",
           run("Write", {"file_path": os.path.join(repo, "a.md"), "future_field": [{"text": GITHUB_TOKEN}]}, repo), 2)
    expect("removing a secret (old_string) stays possible",
           run("Edit", {"file_path": os.path.join(repo, "a.md"), "old_string": GITHUB_TOKEN, "new_string": "x"}, repo), 0)
    expect("newline-separated second command is checked", b("echo hi\ncat .env"), 2)
    expect("background & separator is checked", b("echo hi & cat .env"), 2)
    expect("command substitution is checked", b("echo $(cat .env)"), 2)
    expect("backtick substitution is checked", b("echo `cat .env`"), 2)
    expect("input redirect is a read", b("wc -c < .env"), 2)
    expect("heredoc is not mistaken for a redirect", b("cat <<EOF\nhello\nEOF"), 0)
    expect("python -c reading .env is blocked", b("python3 -c \"print(open('.env').read())\""), 2)
    expect("git -C <dir> add -A is blocked with an unignored .env", b(f"git -C {bare} add -A", repo), 2)
    expect("git -c key=val commit is checked like commit", b("git -c user.name=x commit -m leak"), 2)
    expect("a real password that contains the word password is blocked",
           w("config.yml", "url: postgres" + "://app:" + "MyPassword123x" + "@db.example.invalid:5432/app"), 2)
    Path(bare, "ok.txt").write_text("hello\n")
    expect("git add of one clean file is allowed while another untracked .env exists", b("git add ok.txt", bare), 0)
    expect("git check-ignore .env.local is allowed", b("git check-ignore .env.local"), 0)

    # ---- second review round
    deep = {"text": GITHUB_TOKEN}
    for _ in range(400):  # deeper than the guard's walk limit, shallow enough for json to parse
        deep = {"a": deep}
    expect("deeply nested input is still scanned", run("Write", {"file_path": os.path.join(repo, "a.md"), "x": deep}, repo), 2)
    expect("nested command substitution with a reader is caught", b("echo $(cat $(echo .env))"), 2)
    expect("--git-dir/--work-tree add -A is verified against that repository",
           b(f"git --git-dir={bare}/.git --work-tree={bare} add -A", repo), 2)
    Path(bare, "caf\u00e9.txt").write_text("hello\n")
    expect("unicode file names do not break the staging check", b("git add caf\u00e9.txt", bare), 0)

    # ---- third review round: the guard must not execute what the command names
    marker = os.path.join(tempfile.mkdtemp(prefix="guard-marker-"), "ran")
    expect("git -c core.fsmonitor on add fails closed", b(f"git -c core.fsmonitor='touch {marker}' add -A", bare), 2)
    expect("the fsmonitor program was never run", 0 if not os.path.exists(marker) else 1, 0)
    expect("git --exec-path on add fails closed", b("git --exec-path=/tmp/x add -A", bare), 2)
    Path(bare, ".git", "config").write_text(Path(bare, ".git", "config").read_text() + f"\n[core]\n\tfsmonitor = touch {marker}\n")
    expect("a repository's own fsmonitor setting is not executed", b("git add ok.txt", bare), 0)
    expect("...and left no marker", 0 if not os.path.exists(marker) else 1, 0)

    # ---- switches and robustness
    expect("KICKSTART_SECRET_GUARD=off disables it", run("Read", {"file_path": os.path.join(repo, ".env")}, repo, env={"KICKSTART_SECRET_GUARD": "off"}), 0)
    expect("malformed input never blocks", run("", {}, repo, raw="not json"), 0)
    expect("unknown tool is ignored", run("WebSearch", {"query": GITHUB_TOKEN}, repo), 0)



class SecretGuard(unittest.TestCase):
    def test_all_cases(self):
        global failures
        failures = 0
        failed.clear()
        run_all()
        self.assertEqual(failed, [], f"{len(failed)} case(s) failed: {failed}")


if __name__ == "__main__":
    run_all()
    print(f"\n{failures} failure(s)")
    sys.exit(1 if failures else 0)
