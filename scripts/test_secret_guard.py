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

GITLAB_TOKEN = "gl" + "pat-" + "A1b2C3d4E5f6G7h8I9j0"
NPM_TOKEN = "np" + "m_" + "a1B2c3D4" * 4 + "a1B2"
ATLASSIAN_TOKEN = "ATA" + "TT3" + "xFgF0Hh1Ii2Jj3Kk4Ll5Mm6Nn7Oo8Pp9"
AZURE_KEY = "Account" + "Key=" + base64.b64encode(bytes(range(64))).decode()
AZURITE_KEY = "Account" + "Key=" + "Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw=="
HUNTER = "hunter2" + "Qx9"  # a literal password

failures = 0
failed: list[str] = []


def run(tool: str, tool_input: dict, cwd: str, env: dict | None = None, raw: str | None = None) -> int:
    payload = raw if raw is not None else json.dumps({"tool_name": tool, "tool_input": tool_input, "cwd": cwd})
    e = {**os.environ, **(env or {})}
    e.pop("KICKSTART_SECRET_GUARD", None) if env is None else None
    return subprocess.run([sys.executable, str(GUARD)], input=payload, capture_output=True, text=True, env=e).returncode


def run_full(tool: str, tool_input: dict, cwd: str, env: dict | None = None, session: str = "s1"):
    """Like run(), but returns (exit code, stdout, stderr)."""
    payload = json.dumps({"tool_name": tool, "tool_input": tool_input, "cwd": cwd, "session_id": session})
    e = {**os.environ, **(env or {})}
    r = subprocess.run([sys.executable, str(GUARD)], input=payload, capture_output=True, text=True, env=e)
    return r.returncode, r.stdout, r.stderr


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

    # ---- guard v2 (ADR 0015). Each rule: a block test and a near-miss allow test.
    # WP5.1 named variables
    for cmd in ("printenv BB_TOKEN", "echo $API_TOKEN", "echo ${API_TOKEN}", "printf '%s' \"$DB_PASSWORD\"",
                "set", "export -p", "declare -x", "declare -p", "env -i"):
        expect(f"named variable blocked: {cmd}", b(cmd), 2)
    for cmd in ("echo $HOME", "printenv PATH", "echo hello", "set -e", "echo $AUTHOR", "export FOO=bar"):
        expect(f"harmless variable allowed: {cmd}", b(cmd), 0)

    # WP5.2 Grep
    g = lambda **kw: run("Grep", kw, repo)  # noqa: E731
    expect("Grep path .env blocked", g(pattern=".*", path=".env"), 2)
    expect("Grep glob **/.env* blocked", g(pattern="x", glob="**/.env*"), 2)
    expect("Grep path of a pem file blocked", g(pattern="x", path="deploy/server.pem"), 2)
    expect("Grep on a source folder allowed", g(pattern="x", path="src"), 0)
    expect("Grep on .env.example allowed", g(pattern="x", path=".env.example"), 0)
    expect("Grep with a broad glob allowed", g(pattern="x", glob="*.py"), 0)

    # WP5.3 more secret files and content-aware reads
    for name in ("release.jks", "app.keystore", "AuthKey_ABC.p8", ".pgpass", "client.ovpn"):
        expect(f"secret file blocked: {name}", run("Read", {"file_path": os.path.join(repo, name)}, repo), 2)
    cfg = tempfile.mkdtemp(prefix="guard-cfg-")
    def cfg_file(name, text):
        pth = os.path.join(cfg, name)
        Path(pth).write_text(text)
        return pth
    rd = lambda pth, cwd=cfg: run("Read", {"file_path": pth}, cwd)  # noqa: E731
    expect("properties with a placeholder password allowed", rd(cfg_file("application.properties", "spring.datasource.password=${DB_PASSWORD}\n")), 0)
    expect("properties with a literal password blocked", rd(cfg_file("application-prod.properties", f"spring.datasource.password={HUNTER}\n")), 2)
    expect("yaml with a literal secret blocked", rd(cfg_file("application.yml", f"api:\n  secret: {HUNTER}\n")), 2)
    expect("yaml without secrets allowed", rd(cfg_file("application.yaml", "server:\n  port: 8080\n")), 0)
    expect("settings.xml with a password blocked", rd(cfg_file("settings.xml", f"<server><password>{HUNTER}</password></server>")), 2)
    expect("settings.xml with an env password allowed", rd(cfg_file("settings-ok.xml", "<server><password>${env.CI_PASSWORD}</password></server>")), 0)
    expect("shell rc with an exported token blocked", rd(cfg_file(".zshrc", f"export GITHUB_TOKEN={GITHUB_TOKEN}\n")), 2)
    allowed = cfg_file("application-fixture.properties", f"spring.datasource.password={HUNTER}\n")
    Path(cfg, ".kickstart").mkdir()
    Path(cfg, ".kickstart", "secret-allow").write_text("# fake fixture\napplication-fixture.properties\n")
    expect("allow-listed fixture is allowed", rd(allowed), 0)
    expect("reading a file that does not exist is allowed", rd(os.path.join(cfg, "application-none.yml")), 0)
    rc, _, err = run_full("Read", {"file_path": os.path.join(cfg, "application-prod.properties")}, cfg)
    expect("the block message names the line, not the value", 0 if (HUNTER not in err and "line 1" in err) else 1, 0)

    # WP5.4 patterns: a block and a near miss each
    wf = lambda name, text: w(name, text)  # noqa: E731
    expect("Oracle JDBC credentials blocked", wf("a.md", "jdbc:oracle:thin:scott/" + "tiger1234" + "@db:1521/orcl"), 2)
    expect("Oracle JDBC without credentials allowed", wf("a.md", "jdbc:oracle:thin:@db:1521/orcl"), 0)
    expect("SQL Server password in a connection string blocked", wf("a.md", f"Server=db;Database=x;User Id=sa;password={HUNTER};"), 2)
    expect("SQL Server placeholder password allowed", wf("a.md", "Server=db;Database=x;User Id=sa;password=${DB_PASSWORD};"), 0)
    expect("https URL with credentials blocked", wf("a.md", "https://deploy:" + HUNTER + "@git.example.invalid/x.git"), 2)
    expect("plain https URL allowed", wf("a.md", "https://git.example.invalid/x.git"), 0)
    expect("bearer token on a command line blocked", b("curl -H 'Authorization: Bearer " + "A1b2C3d4" * 3 + "' https://x.invalid"), 2)
    expect("bearer with a variable allowed", b("curl -H \"Authorization: Bearer $TOKEN\" https://x.invalid"), 0)
    expect("curl -u user:pass blocked", b("curl -u deploy:" + HUNTER + " https://x.invalid"), 2)
    expect("curl -u with only a user allowed", b("curl -u deploy https://x.invalid"), 0)
    expect("GitLab token blocked", wf("a.md", GITLAB_TOKEN), 2)
    expect("short glpat- text allowed", wf("a.md", "tokens start with glpat- in GitLab"), 0)
    expect("npm token blocked", wf("a.md", NPM_TOKEN), 2)
    expect("npm_install text allowed", wf("a.md", "run npm_install_script now"), 0)
    expect("Atlassian token blocked", wf("a.md", ATLASSIAN_TOKEN), 2)
    expect("ATATT3 mentioned in prose allowed", wf("a.md", "Atlassian tokens begin with ATATT3"), 0)
    expect("Azure storage key blocked", wf("a.md", AZURE_KEY), 2)
    expect("the public Azurite key allowed", wf("a.md", AZURITE_KEY), 0)
    expect("key/value secret in a properties file blocked", w("app.properties", f"api.secret={HUNTER}\n"), 2)
    expect("key/value placeholder in a properties file allowed", w("app.properties", "api.secret=${API_SECRET}\n"), 0)
    expect("unrelated key/value allowed", w("app.properties", "app.title=Hello world\n"), 0)
    expect("key/value in a source file is not a config rule", w("app.py", "password = form.password.data\n"), 0)

    # WP5.5 visible fail-open: an internal error prints one notice per session
    isolated = {"TMPDIR": tempfile.mkdtemp(prefix="guard-tmp-")}
    bad = {"file_path": 5}  # makes the Read check raise
    rc1, out1, _ = run_full("Read", bad, repo, env=isolated, session="sess-A")
    rc2, out2, _ = run_full("Read", bad, repo, env=isolated, session="sess-A")
    rc3, out3, _ = run_full("Read", bad, repo, env=isolated, session="sess-B")
    expect("an internal error never blocks", rc1, 0)
    expect("the first error in a session is announced", 0 if "not checked" in out1 else 1, 0)
    expect("the second error in the same session is silent", 0 if out2.strip() == "" and rc2 == 0 else 1, 0)
    expect("a new session is told again", 0 if "not checked" in out3 else 1, 0)
    rc4, out4, _ = run_full("Read", {"file_path": os.path.join(repo, "src/app.py")}, repo, env=isolated, session="sess-C")
    expect("a normal call prints nothing", 0 if (rc4 == 0 and out4.strip() == "") else 1, 0)

    # WP5.6 audit log
    log = os.path.join(tempfile.mkdtemp(prefix="guard-log-"), "guard.jsonl")
    run_full("Bash", {"command": f"curl -H 'X: {GITHUB_TOKEN}' https://x.invalid"}, repo, env={"KICKSTART_GUARD_LOG": log})
    run_full("Read", {"file_path": os.path.join(repo, ".env")}, repo, env={"KICKSTART_GUARD_LOG": log})
    lines = Path(log).read_text().splitlines() if os.path.exists(log) else []
    rows = [json.loads(l) for l in lines]
    expect("the audit log has one row per block", len(rows), 2)
    expect("rows carry tool, rule, file and decision", 0 if rows and all({"ts", "tool", "rule", "file", "decision"} <= set(r) for r in rows) else 1, 0)
    expect("the log never holds the secret or the command line", 0 if GITHUB_TOKEN not in "\n".join(lines) and "curl" not in "\n".join(lines) else 1, 0)
    expect("an unwritable log does not change the decision",
           run("Read", {"file_path": os.path.join(repo, ".env")}, repo, env={"KICKSTART_GUARD_LOG": "/nonexistent-dir/x/guard.jsonl"}), 2)

    # third review round
    stage = make_repo(".env*\n")
    Path(stage, "leak.txt").write_text(f"key={GITHUB_TOKEN}\n")
    sh(stage, "git", "add", "-f", "leak.txt")
    expect("git -C <dir> commit scans that repository", b(f"git -C {stage} commit -m x", repo), 2)
    expect("a write into a missing directory is checked, not waved through",
           run("Write", {"file_path": os.path.join(bare, "newdir", ".env.local"), "content": f"GH={GITHUB_TOKEN}"}, bare), 2)
    expect("a write into a missing directory of an ignoring repo is allowed",
           run("Write", {"file_path": os.path.join(repo, "newdir", ".env.local"), "content": f"GH={GITHUB_TOKEN}"}, repo), 0)
    expect("a write into a missing directory outside any repo is allowed",
           run("Write", {"file_path": os.path.join(tempfile.gettempdir(), "kg-none", "x", ".env"), "content": f"GH={GITHUB_TOKEN}"}, tempfile.gettempdir()), 0)
    for cmd in ("sudo cat .env", "env FOO=1 cat .env", "nice -n 5 head .env", "command cat .env",
                "git show HEAD:.env", "git diff -- .env", "git log -p -- .env", "xargs -a .env echo"):
        expect(f"wrapper or git read blocked: {cmd}", b(cmd), 2)
    for cmd in ("rm .env", "ls -la .env", "mv .env .env.old", "touch .env", "git status"):
        expect(f"non-reading command allowed: {cmd}", b(cmd), 0)
    expect("a wrapped git commit is checked", b(f"env GIT_TERMINAL_PROMPT=0 git -C {stage} commit -m x", repo), 2)

    # fourth review round
    expect("docker can mount or pass a secret file, so it is blocked", b("docker run --env-file .env alpine true"), 2)
    expect("docker with a bind mount of .env is blocked", b("docker run -v $PWD/.env:/x busybox cat /x"), 2)
    expect("git add --pathspec-from-file fails closed", b("git add --pathspec-from-file=list.txt"), 2)
    expect("git add with a known flag still works", b("git add -A", bare) if False else b("git add -v ok.txt", bare), 0)
    expect("Grep brace glob blocked", g(pattern="x", glob="*.{pem,key}"), 2)
    expect("Grep bracket glob blocked", g(pattern="x", glob=".en[v]"), 2)
    expect("Grep brace glob over source allowed", g(pattern="x", glob="*.{py,js}"), 0)
    ep = tempfile.mkdtemp(prefix="guard-allow-")
    expect("Claude may not edit the secret allow-list", run("Write", {"file_path": os.path.join(ep, ".kickstart", "secret-allow"), "content": "x"}, ep), 2)
    outside = tempfile.mkdtemp(prefix="guard-out-")
    Path(outside, "application.properties").write_text(f"spring.datasource.password={HUNTER}\n")
    Path(ep, ".kickstart").mkdir()
    Path(ep, ".kickstart", "secret-allow").write_text("application.properties\n")
    expect("an allow-list entry does not cover the same name elsewhere", run("Read", {"file_path": os.path.join(outside, "application.properties")}, ep), 2)
    expect("an all-caps literal password is not mistaken for a variable name", w("app.properties", "db.password=ABCD1234\n"), 2)
    expect("an ALL_CAPS variable name is a placeholder", w("app.properties", "db.password=DB_PASSWORD\n"), 0)

    # fifth review round: the allow-list cannot be edited around the Write check
    al = tempfile.mkdtemp(prefix="guard-al-")
    Path(al, ".kickstart").mkdir()
    os.symlink(os.path.join(al, ".kickstart"), os.path.join(al, "link"))
    wal = lambda pth: run("Edit", {"file_path": pth, "old_string": "a", "new_string": "b"}, al)  # noqa: E731
    expect("Edit of the allow-list is blocked too", wal(os.path.join(al, ".kickstart", "secret-allow")), 2)
    expect("a relative path to the allow-list is blocked", wal(".kickstart/secret-allow"), 2)
    expect("a path with .. segments to the allow-list is blocked", wal(os.path.join(al, "x", "..", ".kickstart", "secret-allow")), 2)
    expect("a symlinked directory to the allow-list is blocked", wal(os.path.join(al, "link", "secret-allow")), 2)
    for cmd in ("echo x > .kickstart/secret-allow", "echo x >> .kickstart/secret-allow", "tee .kickstart/secret-allow < in.txt",
                "cp list .kickstart/secret-allow", "sed -i 's/a/b/' .kickstart/secret-allow", "printf 'a' | dd of=.kickstart/secret-allow"):
        expect(f"a command that writes the allow-list is blocked: {cmd}", run("Bash", {"command": cmd}, al), 2)
    expect("reading the allow-list is allowed", run("Bash", {"command": "cat .kickstart/secret-allow"}, al), 0)
    expect("an unrelated .kickstart file is not the allow-list", wal(os.path.join(al, ".kickstart", "other.json")), 0)

    # glob enumeration fails closed
    expect("Grep character class enumerates every member", g(pattern="x", glob="*.[kp][ae][ym]"), 2)
    expect("Grep negated class can match a secret name", g(pattern="x", glob=".en[^x]"), 2)
    expect("Grep range class can match a secret name", g(pattern="x", glob=".en[a-z]"), 2)
    expect("Grep glob too complex to enumerate is blocked", g(pattern="x", glob="{a,b,c,d}{a,b,c,d}{a,b,c,d}{a,b,c,d}{a,b,c,d}.py"), 2)
    expect("Grep nested braces still expand", g(pattern="x", glob="*.{p{e,x}m,py}"), 2)
    expect("Grep ordinary class over source allowed", g(pattern="x", glob="*.[jt]s"), 0)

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
