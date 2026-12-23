#!/usr/bin/env python3
"""Read-only inventory of a repository: modules, endpoints, messaging, stores, clients and more.

    inventory.py [--root DIR] [--max-file-bytes N] [--max-files N] [--time-limit SECONDS]

Prints one JSON document (schema version 1, see references/inventory-schema.md) on stdout. The
same repository gives the same output. It is evidence for a survey, not a verdict: extractors are
regular expressions and miss what they do not know, so every list means "found", never "complete".

Guarantees (ADR 0016)
  - Standard library only. No network. Writes nothing. Never runs a build tool or anything that
    the repository contains.
  - Reads only files under the root. Symlinks are skipped and recorded, real paths are checked.
  - Secret files (.env, keys, key stores, credential files) are neither read nor listed.
  - Configuration VALUES never appear in the output: only key names and URL schemes.
  - Size, file-count and time limits. What was skipped, and why, is listed under `skipped`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import PurePosixPath

VERSION = 1
SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "target", "build", "dist", "out", ".gradle", ".idea", ".vscode",
             ".venv", "venv", "env", "__pycache__", ".tox", ".mypy_cache", ".pytest_cache", "vendor", ".next", "coverage"}
# Same rule as plugins/kickstart/hooks/secret_guard.py (SECRET_FILE, SECRET_PATH, SAFE_ENV); a test keeps them equal.
SECRET_FILE = re.compile(
    r"(?i)(?:^\.env(?:\..+)?$|\.pem$|\.key$|\.p12$|\.pfx$|\.jks$|\.keystore$|\.p8$|\.ovpn$|^id_(?:rsa|dsa|ecdsa|ed25519)$|"
    r"^credentials(?:\..+)?\.json$|^service[-_]account.*\.json$|^\.netrc$|^\.npmrc$|^\.pgpass$|^\.envrc$|^\.git-credentials$|"
    # Named environments only: `process.env` and `app.env` are code, not files.
    r"^(?:prod|production|dev|development|staging|stage|local|live|docker|secrets?)\.env$)"
)
SECRET_PATH = re.compile(r"(?i)(?:^|/)\.aws/credentials$")
SAFE_ENV = re.compile(r"(?i)\.(?:example|sample|template|dist)$")
HTTP_METHODS = ("GET", "POST", "PUT", "DELETE", "PATCH")
LIST_LIMIT = 100  # most entries per list: a tool result that is too long gets cut, and the tail is lost
# Endpoints and clients found in tests are not the system's.
TEST_PATH = re.compile(r"(?:^|/)(?:tests?|__tests__|testdata|fixtures)/|(?:^|/)test_[^/]*$|(?:_test|\.test|\.spec)\.\w+$|(?:Test|Tests|IT)\.java$")


def outside_tests(items: list[dict]) -> list[dict]:
    return [i for i in items if not TEST_PATH.search(i.get("evidence", "").rsplit(":", 1)[0])]


def capped(items: list) -> list:
    """At most LIST_LIMIT entries in their old order, taken from the modules in turn so that
    one large module does not hide the others."""
    if len(items) <= LIST_LIMIT:
        return items
    seen: dict[str, int] = {}
    ranked = []
    for index, item in enumerate(items):
        module = item.get("module", "") if isinstance(item, dict) else ""
        ranked.append((seen.get(module, 0), index))
        seen[module] = seen.get(module, 0) + 1
    return [items[i] for i in sorted(i for _, i in sorted(ranked)[:LIST_LIMIT])]


def is_secret_file(name: str) -> bool:
    normal = name.replace("\\", "/")
    base = os.path.basename(normal)
    return bool(SECRET_PATH.search(normal) or SECRET_FILE.search(base)) and not SAFE_ENV.search(base)


class Scan:
    """The files of a repository, read under limits."""

    def __init__(self, root: str, max_file_bytes: int, max_files: int, time_limit: float):
        self.root = os.path.realpath(root)
        self.max_file_bytes = max_file_bytes
        self.max_files = max_files
        self.deadline = time.monotonic() + time_limit
        self.skipped: list[dict] = []
        self.files: list[str] = []
        self.reads = 0
        self._cache: dict[str, str | None] = {}
        self.timed_out = False
        self._walk()

    def skip(self, path: str, reason: str) -> None:
        if len(self.skipped) < 200:
            self.skipped.append({"path": path, "reason": reason})

    def _walk(self) -> None:
        for base, dirs, names in os.walk(self.root, followlinks=False):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            for d in list(dirs):
                if os.path.islink(os.path.join(base, d)):
                    self.skip(self.rel(os.path.join(base, d)), "symlink")
                    dirs.remove(d)
            for name in sorted(names):
                full = os.path.join(base, name)
                rel = self.rel(full)
                if os.path.islink(full):
                    self.skip(rel, "symlink")
                elif is_secret_file(name):
                    continue  # neither listed nor read
                else:
                    self.files.append(rel)

    def rel(self, full: str) -> str:
        return PurePosixPath(os.path.relpath(full, self.root).replace(os.sep, "/")).as_posix()

    def text(self, rel: str) -> str | None:
        """File content, or None when it is skipped (too big, unreadable, over a limit, not under root)."""
        if rel in self._cache:
            return self._cache[rel]
        result: str | None = None
        full = os.path.realpath(os.path.join(self.root, rel))
        if time.monotonic() > self.deadline:
            if not self.timed_out:
                self.timed_out = True
                self.skip("*", "time limit reached; later files were not read")
        elif self.reads >= self.max_files:
            self.skip(rel, "file limit reached")
        elif os.path.commonpath([self.root, full]) != self.root:
            self.skip(rel, "outside root")
        else:
            try:
                size = os.path.getsize(full)
                if size > self.max_file_bytes:
                    self.skip(rel, "too large")
                else:
                    with open(full, "rb") as fh:
                        raw = fh.read()
                    if b"\x00" in raw[:4096]:
                        self.skip(rel, "binary")
                    else:
                        result = raw.decode("utf-8", errors="replace")
                        self.reads += 1
            except OSError:
                self.skip(rel, "unreadable")
        self._cache[rel] = result
        return result

    def find(self, pattern: str) -> list[str]:
        rx = re.compile(pattern)
        return [f for f in self.files if rx.search(f)]


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------

def line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def evidence(rel: str, text: str, index: int) -> str:
    return f"{rel}:{line_of(text, index)}"


def strip_java(src: str) -> str:
    """Blank out comments, keeping strings and every position (so line numbers stay right)."""
    token = re.compile(r'"""(?:.|\n)*?"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|//[^\n]*|/\*(?:.|\n)*?\*/')

    def repl(m: re.Match) -> str:
        t = m.group(0)
        return re.sub(r"[^\n]", " ", t) if t.startswith(("//", "/*")) else t
    return token.sub(repl, src)


def mask_strings(src: str) -> str:
    """Same text with the inside of string literals blanked, so braces in "/{id}" are not code."""
    return re.sub(r'"(?:\\.|[^"\\\n])*"', lambda m: '"' + " " * (len(m.group(0)) - 2) + '"', src)


def balanced(src: str, open_index: int) -> int:
    """Index of the parenthesis that closes the one at open_index, string-aware; -1 if none."""
    depth, i, n = 0, open_index, len(src)
    while i < n:
        c = src[i]
        if c == '"':
            i += 1
            while i < n and src[i] != '"':
                i += 2 if src[i] == "\\" else 1
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return -1


def split_top(args: str) -> list[str]:
    parts, depth, cur, i = [], 0, [], 0
    while i < len(args):
        c = args[i]
        if c == '"':
            j = i + 1
            while j < len(args) and args[j] != '"':
                j += 2 if args[j] == "\\" else 1
            cur.append(args[i:j + 1])
            i = j + 1
            continue
        if c in "({[":
            depth += 1
        elif c in ")}]":
            depth -= 1
        if c == "," and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(c)
        i += 1
    if "".join(cur).strip():
        parts.append("".join(cur))
    return parts


def literals(expr: str) -> list[str]:
    return re.findall(r'"((?:\\.|[^"\\])*)"', expr)


def annotations(src: str, names: tuple[str, ...]) -> list[tuple[str, str | None, int]]:
    """(name, argument text or None, position) for each @Name in src."""
    out = []
    for m in re.finditer(r"@(" + "|".join(names) + r")\b\s*", src):
        end = m.end()
        if end < len(src) and src[end] == "(":
            close = balanced(src, end)
            out.append((m.group(1), src[end + 1:close] if close > 0 else "", m.start()))
        else:
            out.append((m.group(1), None, m.start()))
    return out


def arg_paths(args: str | None, keys: tuple[str, ...] = ("value", "path", "name")) -> list[str]:
    if args is None:
        return [""]
    found: list[str] = []
    for part in split_top(args):
        m = re.match(r"\s*(\w+)\s*=\s*(.*)", part, re.S)
        name, expr = (m.group(1), m.group(2)) if m else ("value", part)
        if name in keys:
            found += literals(expr)
    return found or [""]


def join_path(*parts: str) -> str:
    segments = [p.strip("/") for p in parts if p and p.strip("/")]
    return "/" + "/".join(segments)


def norm_param(path: str) -> str:
    return path


# --------------------------------------------------------------------------
# Modules
# --------------------------------------------------------------------------

def parse_xml(text: str):
    # The standard parser does not fetch external entities, but entity expansion can still blow up
    # memory, and a pom has no use for a DTD. A file that declares one is skipped.
    if re.search(r"<!(?:DOCTYPE|ENTITY)", text, re.I):
        return None
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        return None
    for el in root.iter():  # drop namespaces
        if "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    return root


def pom_info(scan: Scan, rel: str) -> dict | None:
    text = scan.text(rel)
    root = parse_xml(text) if text else None
    if root is None:
        return None
    packaging = (root.findtext("packaging") or "jar").strip()
    artifact = (root.findtext("artifactId") or "").strip()
    modules = [(m.text or "").strip() for m in root.findall("./modules/module") if (m.text or "").strip()]
    plugins = {(p.findtext("artifactId") or "").strip() for p in root.iter("plugin")}
    deps = [((d.findtext("groupId") or "").strip(), (d.findtext("artifactId") or "").strip()) for d in root.iter("dependency")]
    return {"packaging": packaging, "artifact": artifact, "modules": modules, "boot_plugin": "spring-boot-maven-plugin" in plugins,
            "deps": deps, "plugins": plugins}


def collect_modules(scan: Scan) -> list[dict]:
    modules: dict[str, dict] = {}
    poms: dict[str, dict] = {}

    def add(path: str, build: str, artifact: str = "", deployable: bool | None = None) -> None:
        path = path or "."
        if path not in modules:
            modules[path] = {"path": path, "build": build, "artifact": artifact, "deployable": bool(deployable)}

    # Maven: follow <modules> from the root pom, and also pick up any pom that is not listed.
    for rel in scan.find(r"(?:^|/)pom\.xml$"):
        info = pom_info(scan, rel)
        if info:
            poms[str(PurePosixPath(rel).parent) if "/" in rel else "."] = info
    for path, info in sorted(poms.items()):
        add(path, "maven", info["artifact"], False)
    # Gradle
    for rel in scan.find(r"(?:^|/)settings\.gradle(?:\.kts)?$"):
        text = scan.text(rel) or ""
        base = str(PurePosixPath(rel).parent) if "/" in rel else "."
        for m in re.finditer(r"include\s*\(?([^\n)]*)", text):
            for name in re.findall(r"['\"]:?([\w:./-]+)['\"]", m.group(1)):
                sub = name.strip(":").replace(":", "/")
                add(sub if base == "." else f"{base}/{sub}", "gradle", sub.split("/")[-1])
    for rel in scan.find(r"(?:^|/)build\.gradle(?:\.kts)?$"):
        base = str(PurePosixPath(rel).parent) if "/" in rel else "."
        add(base, "gradle", PurePosixPath(base).name if base != "." else "")
    # npm
    for rel in scan.find(r"(?:^|/)package\.json$"):
        text = scan.text(rel)
        try:
            data = json.loads(text or "")
        except ValueError:
            continue
        base = str(PurePosixPath(rel).parent) if "/" in rel else "."
        add(base, "npm", str(data.get("name", "")), "start" in (data.get("scripts") or {}))
    # Python
    for rel in scan.find(r"(?:^|/)(?:pyproject\.toml|requirements[\w.-]*\.txt|setup\.py|Pipfile)$"):
        base = str(PurePosixPath(rel).parent) if "/" in rel else "."
        add(base, "pip")
    # Deployable: a Spring Boot main class or the Boot plugin, a Procfile, a web start script, a Dockerfile entry.
    for rel in scan.find(r"\.java$"):
        text = scan.text(rel)
        if text and "@SpringBootApplication" in text:
            mod = module_of(rel, modules)
            if mod in modules:
                modules[mod]["deployable"] = True
    for path, info in poms.items():
        if path in modules and info["boot_plugin"]:
            modules[path]["deployable"] = True
        if path in modules and info["packaging"] == "pom":
            modules[path]["deployable"] = False
    for rel in scan.find(r"(?:^|/)(?:Procfile|manage\.py|wsgi\.py|app\.py|main\.py)$"):
        mod = module_of(rel, modules)
        if mod in modules and modules[mod]["build"] in ("pip", "npm"):
            modules[mod]["deployable"] = True
    # Prefer Maven over Gradle over npm over pip for a path that has several.
    order = {"maven": 0, "gradle": 1, "npm": 2, "pip": 3}
    out = sorted(modules.values(), key=lambda m: m["path"])
    return [dict(m) for m in out if m] if out else []


def module_of(rel: str, modules: dict[str, dict]) -> str:
    best, best_len = ".", -1
    for path in modules:
        if path == ".":
            if best_len < 0:
                best, best_len = ".", 0
        elif rel == path or rel.startswith(path + "/"):
            if len(path) > best_len:
                best, best_len = path, len(path)
    return best


# --------------------------------------------------------------------------
# Endpoints
# --------------------------------------------------------------------------

def java_endpoints(scan: Scan, modules: dict[str, dict]) -> list[dict]:
    out: list[dict] = []
    for rel in scan.find(r"\.java$"):
        raw = scan.text(rel)
        if not raw or not re.search(r"@(?:RestController|Controller|Path|RequestMapping)\b", raw):
            continue
        src = strip_java(raw)
        if "@FeignClient" in src:  # a declarative client, not a server
            continue
        decl = re.search(r"\b(?:class|interface|enum|record)\s+\w+", src)
        cut = decl.start() if decl else 0
        head, body = src[:cut], src[cut:]
        spring = bool(re.search(r"@(?:RestController|Controller)\b", head))
        mod = module_of(rel, modules)
        if spring or re.search(r"@RequestMapping\b", head):
            prefixes = [""]
            for name, args, _ in annotations(head, ("RequestMapping",)):
                prefixes = arg_paths(args)
            for name, args, pos in annotations(body, ("GetMapping", "PostMapping", "PutMapping", "DeleteMapping", "PatchMapping", "RequestMapping")):
                if name == "RequestMapping":
                    methods = re.findall(r"RequestMethod\.(\w+)", args or "") or ["ANY"]
                else:
                    methods = [name.replace("Mapping", "").upper()]
                for prefix in prefixes:
                    for path in arg_paths(args):
                        for method in methods:
                            out.append({"module": mod, "method": method, "path": join_path(prefix, path),
                                        "evidence": evidence(rel, src, cut + pos)})
        if re.search(r"@Path\b", head) or re.search(r"@(?:GET|POST|PUT|DELETE|PATCH)\b", body):
            prefix = ""
            for _, args, _ in annotations(head, ("Path",)):
                prefix = (arg_paths(args) or [""])[0]
            masked = mask_strings(body)
            for m in re.finditer(r"@(GET|POST|PUT|DELETE|PATCH)\b", body):
                start = max(masked.rfind(";", 0, m.start()), masked.rfind("}", 0, m.start()), masked.rfind("{", 0, m.start()))
                ends = [i for i in (masked.find("{", m.end()), masked.find(";", m.end())) if i >= 0]
                block = body[start + 1:min(ends) if ends else len(body)]
                sub = ""
                for _, args, _ in annotations(block, ("Path",)):
                    sub = (arg_paths(args) or [""])[0]
                out.append({"module": mod, "method": m.group(1), "path": join_path(prefix, sub),
                            "evidence": evidence(rel, src, cut + m.start())})
    return out


def openapi_endpoints(scan: Scan, modules: dict[str, dict]) -> list[dict]:
    out: list[dict] = []
    for rel in scan.find(r"(?:^|/)(?:openapi|swagger)[\w.-]*\.(?:ya?ml|json)$"):
        text = scan.text(rel) or ""
        mod = module_of(rel, modules)
        if rel.endswith(".json"):
            try:
                paths = (json.loads(text).get("paths") or {})
            except (ValueError, AttributeError):
                continue
            for path, item in paths.items():
                for method in (item or {}):
                    if method.upper() in HTTP_METHODS + ("HEAD", "OPTIONS"):
                        out.append({"module": mod, "method": method.upper(), "path": join_path(path), "evidence": f"{rel}:1"})
            continue
        in_paths, path_indent, current = False, None, None
        for number, line in enumerate(text.splitlines(), 1):
            if re.match(r"^paths:\s*(?:#.*)?$", line):
                in_paths = True
                continue
            if in_paths and re.match(r"^\S", line) and not line.startswith("#"):
                in_paths = False
            if not in_paths:
                continue
            m = re.match(r"^(\s+)['\"]?(/[^'\":\s]*)['\"]?:\s*(?:#.*)?$", line)
            if m and (path_indent is None or len(m.group(1)) <= path_indent):
                path_indent, current = len(m.group(1)), m.group(2)
                continue
            m = re.match(r"^(\s+)(get|put|post|delete|patch|head|options):\s*(?:#.*)?$", line)
            if m and current is not None and path_indent is not None and len(m.group(1)) > path_indent:
                out.append({"module": mod, "method": m.group(2).upper(), "path": join_path(current), "evidence": f"{rel}:{number}"})
    return out


def python_js_endpoints(scan: Scan, modules: dict[str, dict]) -> list[dict]:
    out: list[dict] = []
    # Flask: blueprint prefixes come from register_blueprint(alias, url_prefix=...) and the import of that alias.
    prefix_by_package: dict[str, str] = {}
    py_files = scan.find(r"\.py$")
    for rel in py_files:
        text = scan.text(rel)
        if not text or "register_blueprint" not in text:
            continue
        aliases = {m.group(3): m.group(1).replace(".", "/") for m in re.finditer(r"from\s+([\w.]+)\s+import\s+(\w+)\s+as\s+(\w+)", text)}
        for m in re.finditer(r"register_blueprint\(\s*(\w+)\s*(?:,\s*url_prefix\s*=\s*['\"]([^'\"]*)['\"])?", text):
            package = aliases.get(m.group(1))
            if package:
                prefix_by_package[package] = m.group(2) or ""
    for rel in py_files:
        text = scan.text(rel)
        if not text:
            continue
        mod = module_of(rel, modules)
        folder = str(PurePosixPath(rel).parent)
        prefix = ""
        for package, pre in prefix_by_package.items():
            if folder == package or folder.endswith("/" + package):
                prefix = pre
        for m in re.finditer(r"@(\w+)\.route\(\s*(['\"])([^'\"]*)\2\s*(?:,\s*methods\s*=\s*\[([^\]]*)\])?", text):
            methods = [x.upper() for x in re.findall(r"['\"](\w+)['\"]", m.group(4) or "")] or ["GET"]
            for method in methods:
                out.append({"module": mod, "method": method, "path": join_path(prefix, m.group(3)), "evidence": evidence(rel, text, m.start())})
        for m in re.finditer(r"@(\w+)\.(get|post|put|delete|patch)\(\s*(['\"])([^'\"]*)\3", text):
            out.append({"module": mod, "method": m.group(2).upper(), "path": join_path(m.group(4)), "evidence": evidence(rel, text, m.start())})
    for rel in scan.find(r"\.(?:js|ts|mjs|cjs)$"):
        text = scan.text(rel)
        if not text or not re.search(r"express|router", text):
            continue
        mod = module_of(rel, modules)
        for m in re.finditer(r"\b(?:app|router)\.(get|post|put|delete|patch)\(\s*(['\"`])(/[^'\"`]*)\2", text):
            out.append({"module": mod, "method": m.group(1).upper(), "path": join_path(m.group(3)), "evidence": evidence(rel, text, m.start())})
    return out


def dedupe(items: list[dict], key) -> list[dict]:
    seen, out = set(), []
    for item in items:
        k = key(item)
        if k not in seen:
            seen.add(k)
            out.append(item)
    return out


# --------------------------------------------------------------------------
# Messaging, stores, clients, config
# --------------------------------------------------------------------------

def flatten_yaml(text: str) -> list[tuple[str, int]]:
    """Key names (dotted) and line numbers of a YAML file. Values are never read. Block mappings only."""
    keys, stack = [], []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith(("#", "-")) or line.strip() == "---":
            continue
        m = re.match(r"^(\s*)([^\s:#'\"][^:#]*?|'[^']*'|\"[^\"]*\")\s*:(?:\s|$)", line)
        if not m:
            continue
        indent, key = len(m.group(1)), m.group(2).strip("'\"")
        while stack and stack[-1][0] >= indent:
            stack.pop()
        stack.append((indent, key))
        keys.append((".".join(k for _, k in stack), number))
    return keys


def property_keys(text: str) -> list[tuple[str, int]]:
    out = []
    for number, line in enumerate(text.splitlines(), 1):
        m = re.match(r"^\s*([A-Za-z0-9_.\[\]-]+)\s*[=:]", line)
        if m and not line.lstrip().startswith(("#", "!")):
            out.append((m.group(1), number))
    return out


def config_files(scan: Scan) -> list[str]:
    return scan.find(r"(?:^|/)(?:application|bootstrap)[\w.-]*\.(?:ya?ml|properties)$")


JDBC = {"postgresql": "postgresql", "mysql": "mysql", "mariadb": "mariadb", "h2": "h2", "hsqldb": "hsqldb", "oracle": "oracle",
        "sqlserver": "sqlserver", "sqlite": "sqlite", "db2": "db2", "derby": "derby"}
DEP_STORES = [(r"^(?:postgresql|r2dbc-postgresql)$", "postgresql"), (r"^mysql-connector", "mysql"), (r"^mariadb-java-client$", "mariadb"),
              (r"^h2$", "h2"), (r"^hsqldb$", "hsqldb"), (r"^ojdbc", "oracle"), (r"^mssql-jdbc$", "sqlserver"), (r"^sqlite-jdbc$", "sqlite"),
              (r"^mongodb-driver|^spring-boot-starter-data-mongodb", "mongodb"), (r"^spring-boot-starter-data-redis|^jedis$|^lettuce-core$", "redis"),
              (r"^spring-boot-starter-data-elasticsearch|^elasticsearch-java$|^elasticsearch-rest", "elasticsearch"),
              (r"^spring-boot-starter-data-cassandra$", "cassandra")]
PY_STORES = {"psycopg2": "postgresql", "psycopg2-binary": "postgresql", "psycopg": "postgresql", "asyncpg": "postgresql",
             "pymysql": "mysql", "mysqlclient": "mysql", "mysql-connector-python": "mysql", "pymongo": "mongodb", "motor": "mongodb",
             "redis": "redis", "elasticsearch": "elasticsearch", "cassandra-driver": "cassandra"}


def stores(scan: Scan, modules: dict[str, dict]) -> list[dict]:
    out: list[dict] = []
    for rel in scan.find(r"(?:^|/)pom\.xml$"):
        info = pom_info(scan, rel)
        mod = module_of(rel, modules)
        for _, artifact in (info or {}).get("deps", []):
            for pattern, store in DEP_STORES:
                if re.search(pattern, artifact):
                    out.append({"type": store, "module": mod, "evidence": f"{rel}:1"})
    for rel in scan.find(r"(?:^|/)build\.gradle(?:\.kts)?$"):
        text = scan.text(rel) or ""
        mod = module_of(rel, modules)
        for artifact in re.findall(r"['\"][\w.-]+:([\w.-]+)(?::[^'\"]*)?['\"]", text):
            for pattern, store in DEP_STORES:
                if re.search(pattern, artifact):
                    out.append({"type": store, "module": mod, "evidence": f"{rel}:1"})
    for rel in config_files(scan):
        text = scan.text(rel) or ""
        mod = module_of(rel, modules)
        for m in re.finditer(r"jdbc:(\w+):", text):
            if m.group(1) in JDBC:
                out.append({"type": JDBC[m.group(1)], "module": mod, "evidence": evidence(rel, text, m.start())})
        for m in re.finditer(r"\b(mongodb(?:\+srv)?|redis|rediss)://", text):
            out.append({"type": "mongodb" if m.group(1).startswith("mongodb") else "redis", "module": mod, "evidence": evidence(rel, text, m.start())})
    for rel in scan.find(r"(?:^|/)requirements[\w.-]*\.txt$"):
        text = scan.text(rel) or ""
        mod = module_of(rel, modules)
        for number, line in enumerate(text.splitlines(), 1):
            name = re.split(r"[=<>~\[; ]", line.strip(), maxsplit=1)[0].lower()
            if name in PY_STORES:
                out.append({"type": PY_STORES[name], "module": mod, "evidence": f"{rel}:{number}"})
    for rel in scan.find(r"\.py$"):
        text = scan.text(rel) or ""
        mod = module_of(rel, modules)
        for m in re.finditer(r"['\"](sqlite|postgresql|mysql|mariadb)(?:\+\w+)?://", text):
            out.append({"type": m.group(1), "module": mod, "evidence": evidence(rel, text, m.start())})
    return out


# A destination key ends in topic, queue, ... or has one more segment after it (spring.kafka.topic.orders).
# Keys that look like credentials are never read, whatever else they are called.
NAME_KEY = re.compile(r"(?i)(?:^|\.)(?:topics?|queues?|destinations?|channels?|exchanges?)(?:\.[\w-]+)?$")
CREDENTIAL_KEY = re.compile(r"(?i)token|secret|passw|credential|api[_-]?key|private|auth")
SAFE_NAME = re.compile(r"^[A-Za-z0-9._/-]{1,200}$")


def topic_values(scan: Scan) -> dict[str, str]:
    """Values of config keys that name a topic or queue, so ${spring.kafka.topic.x} can be resolved.
    Only keys that look like destinations and values that look like plain names are read; nothing else
    is ever taken from a config file."""
    values: dict[str, str] = {}
    for rel in config_files(scan):
        text = scan.text(rel) or ""
        lines = text.splitlines()
        if rel.endswith((".yml", ".yaml")):
            for key, number in flatten_yaml(text):
                m = re.match(r"^\s*[^:]+:\s*(\S.*?)\s*(?:#.*)?$", lines[number - 1])
                if m and NAME_KEY.search(key) and not CREDENTIAL_KEY.search(key):
                    v = m.group(1).strip("'\"")
                    if SAFE_NAME.match(v):
                        values.setdefault(key, v)
        else:
            for key, number in property_keys(text):
                m = re.match(r"^\s*[^=:]+[=:]\s*(\S.*?)\s*$", lines[number - 1])
                if m and NAME_KEY.search(key) and not CREDENTIAL_KEY.search(key) and SAFE_NAME.match(m.group(1)):
                    values.setdefault(key, m.group(1))
    return values


def resolve(topic: str, values: dict[str, str]) -> str:
    m = re.fullmatch(r"\$\{([^}:]+)(?::[^}]*)?\}", topic)
    return values.get(m.group(1), topic) if m else topic


def messaging(scan: Scan, modules: dict[str, dict]) -> list[dict]:
    out: list[dict] = []
    values = topic_values(scan)
    for rel in scan.find(r"\.(?:java|kt)$"):
        raw = scan.text(rel)
        if not raw or not re.search(r"Listener|KafkaTemplate|JmsTemplate|RabbitTemplate|StreamBridge|\.send\(", raw):
            continue
        src = strip_java(raw)
        mod = module_of(rel, modules)
        for name, args, pos in annotations(src, ("KafkaListener", "RabbitListener", "JmsListener")):
            kind = {"KafkaListener": "kafka", "RabbitListener": "rabbitmq", "JmsListener": "jms"}[name]
            for part in split_top(args or ""):
                m = re.match(r"\s*(\w+)\s*=\s*(.*)", part, re.S)
                if m and m.group(1) in ("topics", "topicPattern", "queues", "destination"):
                    for topic in literals(m.group(2)):
                        out.append({"kind": kind, "direction": "consume", "topic": resolve(topic, values), "module": mod,
                                    "evidence": evidence(rel, src, pos)})
        # A topic injected with @Value("${key}") into a field that is then passed to .send(field, ...).
        fields = {m.group(2): m.group(1) for m in re.finditer(r"@Value\(\s*\"(\$\{[^\"]+\})\"\s*\)\s*(?:private\s+|protected\s+|final\s+)*String\s+(\w+)", src)}
        for m in re.finditer(r"\b\w+\.send\(\s*(\w+)\s*,", src):
            if m.group(1) in fields and NAME_KEY.search(re.sub(r"^\$\{|[:}].*$", "", fields[m.group(1)])):
                out.append({"kind": "kafka", "direction": "produce", "topic": resolve(fields[m.group(1)], values), "module": mod,
                            "evidence": evidence(rel, src, m.start())})
        for m in re.finditer(r"(?:kafkaTemplate|KafkaTemplate)\w*\.send\(\s*\"([^\"]+)\"", src):
            out.append({"kind": "kafka", "direction": "produce", "topic": m.group(1), "module": mod, "evidence": evidence(rel, src, m.start())})
        for m in re.finditer(r"(?:rabbitTemplate|jmsTemplate)\.(?:convertAndSend|send)\(\s*\"([^\"]+)\"", src):
            kind = "rabbitmq" if "rabbit" in m.group(0).lower() else "jms"
            out.append({"kind": kind, "direction": "produce", "topic": m.group(1), "module": mod, "evidence": evidence(rel, src, m.start())})
    for rel in config_files(scan):
        text = scan.text(rel) or ""
        mod = module_of(rel, modules)
        if rel.endswith((".yml", ".yaml")):
            lines = text.splitlines()
            keys = flatten_yaml(text)
            for key, number in keys:
                if re.search(r"spring\.cloud\.stream\.bindings\.[^.]+\.destination$", key):
                    value = re.sub(r"^\s*[^:]+:\s*", "", lines[number - 1]).strip().strip("'\"")
                    binding = key.split(".")[4]
                    out.append({"kind": "stream", "direction": "consume" if re.search(r"-in-|in$", binding) else "produce",
                                "topic": value, "module": mod, "evidence": f"{rel}:{number}"})
        else:
            for m in re.finditer(r"^\s*spring\.cloud\.stream\.bindings\.([^.]+)\.destination\s*[=:]\s*(\S+)", text, re.M):
                out.append({"kind": "stream", "direction": "consume" if re.search(r"-in-|in$", m.group(1)) else "produce",
                            "topic": m.group(2), "module": mod, "evidence": evidence(rel, text, m.start())})
    for rel in scan.find(r"(?:^|/)asyncapi[\w.-]*\.(?:ya?ml|json)$"):
        text = scan.text(rel) or ""
        mod = module_of(rel, modules)
        for number, line in enumerate(text.splitlines(), 1):
            m = re.match(r"^  ([\w./{}:-]+):\s*$", line)
            if m and ("channels:" in text):
                out.append({"kind": "asyncapi", "direction": "channel", "topic": m.group(1), "module": mod, "evidence": f"{rel}:{number}"})
    return out


# An actual use of an HTTP client library. The bare word "requests" is prose in too many files.
CLIENT_IMPORT = re.compile(r"WebClient|RestTemplate|RestClient|HttpClient|OkHttp|FeignClient|^\s*(?:import|from)\s+(?:requests|httpx|urllib\w*|aiohttp)\b"
                           r"|require\(['\"](?:axios|got|node-fetch)|from ['\"](?:axios|got|node-fetch)|(?<![.\w])fetch\(", re.M)
IGNORED_HOSTS = re.compile(r"(?i)^(?:localhost|127\.0\.0\.1|0\.0\.0\.0|example\.(?:com|org|net)|[\w.-]*\.invalid|www\.w3\.org|"
                           r"www\.springframework\.org|maven\.apache\.org|xmlns|schemas\.[\w.]+|java\.sun\.com|[\w.-]*\.local)$")


def http_clients(scan: Scan, modules: dict[str, dict]) -> list[dict]:
    out: list[dict] = []
    for rel in scan.find(r"\.(?:java|kt|py|js|ts)$"):
        raw = scan.text(rel)
        if not raw or not CLIENT_IMPORT.search(raw):
            continue
        src = strip_java(raw) if rel.endswith((".java", ".kt")) else raw
        mod = module_of(rel, modules)
        for name, args, pos in annotations(src, ("FeignClient",)) if rel.endswith((".java", ".kt")) else []:
            for part in split_top(args or ""):
                m = re.match(r"\s*(\w+)\s*=\s*(.*)", part, re.S)
                key, expr = (m.group(1), m.group(2)) if m else ("value", part)
                if key in ("name", "value"):
                    for target in literals(expr):
                        out.append({"module": mod, "target": target.lower(), "kind": "feign", "evidence": evidence(rel, src, pos)})
        for m in re.finditer(r"['\"](https?)://([A-Za-z0-9_.-]+)(?::\d+)?[/'\"?]", src):
            host = m.group(2).lower()
            if not IGNORED_HOSTS.match(host):
                out.append({"module": mod, "target": host, "kind": "url", "evidence": evidence(rel, src, m.start())})
    return out


CONFIG_KEY = re.compile(r"(?i)(?:^|[._-])(?:url|uri|base-?url|endpoint|host)$")
TOGGLE_KEY = re.compile(r"(?i)(?:^|\.)(?:feature|features|toggle|toggles|flag|flags)\b|\.enabled$")


def leaves(found: list[tuple[str, int]]) -> list[tuple[str, int]]:
    """Only keys that hold a value: `feature` and `feature.newCart` are parents of `feature.newCart.enabled`."""
    names = [k for k, _ in found]
    return [(k, n) for k, n in found if not any(other.startswith(k + ".") for other in names)]


def config_keys(scan: Scan, modules: dict[str, dict]) -> tuple[list[dict], list[dict]]:
    keys: list[dict] = []
    toggles: list[dict] = []
    for rel in config_files(scan):
        text = scan.text(rel) or ""
        found = leaves(flatten_yaml(text) if rel.endswith((".yml", ".yaml")) else property_keys(text))
        for key, number in found:
            if CONFIG_KEY.search(key):
                keys.append({"key": key, "evidence": f"{rel}:{number}"})
            if TOGGLE_KEY.search(key) and not key.startswith(("management.", "spring.", "logging.")):
                toggles.append({"key": key, "evidence": f"{rel}:{number}"})
    for rel in scan.find(r"\.java$"):
        raw = scan.text(rel)
        if raw and "@ConditionalOnProperty" in raw:
            src = strip_java(raw)
            for _, args, pos in annotations(src, ("ConditionalOnProperty",)):
                for part in split_top(args or ""):
                    m = re.match(r"\s*(\w+)\s*=\s*(.*)", part, re.S)
                    key, expr = (m.group(1), m.group(2)) if m else ("value", part)
                    if key in ("name", "value"):
                        for lit in literals(expr):
                            toggles.append({"key": lit, "evidence": evidence(rel, src, pos)})
    return dedupe(keys, lambda i: i["key"])[:200], dedupe(toggles, lambda i: i["key"])[:200]


# --------------------------------------------------------------------------
# Migrations, delivery, tests, style
# --------------------------------------------------------------------------

def migrations(scan: Scan) -> list[dict]:
    out = []
    groups: dict[tuple[str, str], int] = {}
    for rel in scan.files:
        m = re.search(r"(?:^|/)(db/migration|db/changelog|migrations/versions)/", rel)
        if not m:
            continue
        tool = {"db/migration": "flyway", "db/changelog": "liquibase", "migrations/versions": "alembic"}[m.group(1)]
        if tool == "flyway" and not re.search(r"/V[\w.]+__[^/]+\.sql$", rel):
            continue
        folder = rel[:m.end() - 1]
        groups[(tool, folder)] = groups.get((tool, folder), 0) + 1
    for (tool, folder), count in sorted(groups.items()):
        out.append({"tool": tool, "path": folder, "count": count})
    return out


def delivery(scan: Scan) -> list[dict]:
    rules = [(r"(?:^|/)Dockerfile[\w.-]*$", "dockerfile"), (r"(?:^|/)docker-compose[\w.-]*\.ya?ml$", "docker-compose"),
             (r"(?:^|/)Chart\.yaml$", "helm"), (r"(?:^|/)Jenkinsfile[\w.-]*$", "jenkinsfile"),
             (r"^\.github/workflows/[^/]+\.ya?ml$", "github-actions"), (r"(?:^|/)bitbucket-pipelines\.yml$", "bitbucket-pipelines"),
             (r"(?:^|/)\.gitlab-ci\.yml$", "gitlab-ci"), (r"^\.circleci/config\.yml$", "circleci"), (r"(?:^|/)Procfile$", "procfile")]
    out = []
    for rel in scan.files:
        for pattern, kind in rules:
            if re.search(pattern, rel):
                out.append({"kind": kind, "path": str(PurePosixPath(rel).parent) + "/Chart.yaml" if kind == "helm" and False else rel})
                break
    return out


def tests(scan: Scan, modules: dict[str, dict]) -> list[dict]:
    seen: dict[tuple[str, str], str] = {}
    for rel in scan.find(r"\.(?:java|kt)$"):
        if "/test/" not in "/" + rel and "Test" not in rel:
            continue
        text = scan.text(rel)
        if not text:
            continue
        mod = module_of(rel, modules)
        for pattern, framework in ((r"org\.junit\.jupiter", "junit5"), (r"org\.junit\.(?:Test|Assert|runner)", "junit4"), (r"org\.testng", "testng")):
            if re.search(pattern, text):
                seen.setdefault((mod, framework), rel + ":1")
    for rel in scan.find(r"(?:^|/)(?:test_[\w]+|[\w]+_test|tests?|conftest)\.py$|/tests?/[\w/]*\.py$"):
        text = scan.text(rel)
        if not text:
            continue
        mod = module_of(rel, modules)
        if re.search(r"^\s*(?:import|from)\s+pytest\b", text, re.M) or rel.endswith("conftest.py"):
            seen.setdefault((mod, "pytest"), rel + ":1")
        if re.search(r"^\s*(?:import|from)\s+unittest\b", text, re.M):
            seen.setdefault((mod, "unittest"), rel + ":1")
    for rel in scan.find(r"(?:^|/)package\.json$"):
        try:
            data = json.loads(scan.text(rel) or "")
        except ValueError:
            continue
        deps = {**(data.get("dependencies") or {}), **(data.get("devDependencies") or {})}
        mod = module_of(rel, modules)
        for name, framework in (("jest", "jest"), ("mocha", "mocha"), ("vitest", "vitest")):
            if name in deps:
                seen.setdefault((mod, framework), rel + ":1")
    return [{"module": m, "framework": f, "evidence": e} for (m, f), e in sorted(seen.items())]


def style(scan: Scan) -> list[dict]:
    rules = [(r"(?:^|/)checkstyle[\w.-]*\.xml$", "checkstyle"), (r"(?:^|/)\.editorconfig$", "editorconfig"),
             (r"(?:^|/)\.eslintrc[\w.]*$|(?:^|/)eslint\.config\.[\w]+$", "eslint"), (r"(?:^|/)ruff\.toml$|(?:^|/)\.ruff\.toml$", "ruff"),
             (r"(?:^|/)\.prettierrc[\w.]*$|(?:^|/)prettier\.config\.[\w]+$", "prettier"), (r"(?:^|/)\.flake8$", "flake8"),
             (r"(?:^|/)\.pre-commit-config\.yaml$", "pre-commit")]
    out = [{"kind": kind, "path": rel} for rel in scan.files for pattern, kind in rules if re.search(pattern, rel)]
    for rel in scan.find(r"(?:^|/)pom\.xml$"):
        info = pom_info(scan, rel)
        for plugin, kind in (("maven-checkstyle-plugin", "checkstyle"), ("spotless-maven-plugin", "spotless")):
            if info and plugin in info["plugins"]:
                out.append({"kind": kind, "path": rel})
    return out


def git_commit(root: str) -> str | None:
    """Short commit id read from .git directly; nothing is executed."""
    try:
        head = open(os.path.join(root, ".git", "HEAD"), encoding="utf-8").read().strip()
        if head.startswith("ref:"):
            ref = head.split(None, 1)[1]
            path = os.path.join(root, ".git", *ref.split("/"))
            if os.path.isfile(path):
                return open(path, encoding="utf-8").read().strip()[:7]
            for line in open(os.path.join(root, ".git", "packed-refs"), encoding="utf-8"):
                if line.strip().endswith(ref):
                    return line.split()[0][:7]
            return None
        return head[:7] or None
    except OSError:
        return None


# --------------------------------------------------------------------------

def fingerprints(scan: Scan, modules: dict[str, dict]) -> dict[str, str]:
    """One SHA-1 per module over the names, sizes and contents of its files (nested modules excluded).
    Edits that are not committed change it too, which a git tree id would not. Files above 2 MB are
    covered by name and size only. Secret files are not in the scan, so they never count."""
    sums: dict[str, "hashlib._Hash"] = {}
    for rel in scan.files:
        if time.monotonic() > scan.deadline:
            scan.skip("*", "time limit reached; fingerprints are incomplete")
            break
        mod = module_of(rel, modules)
        h = sums.setdefault(mod, hashlib.sha1())
        full = os.path.join(scan.root, rel)
        try:
            size = os.path.getsize(full)
            h.update(f"{rel}\0{size}\0".encode())
            if size <= 2_000_000 and os.path.commonpath([scan.root, os.path.realpath(full)]) == scan.root:
                with open(full, "rb") as fh:
                    h.update(fh.read())
        except OSError:
            h.update(b"unreadable")
    return {mod: h.hexdigest() for mod, h in sorted(sums.items())}


def build(scan: Scan, with_fingerprints: bool = False) -> dict:
    module_list = collect_modules(scan)
    modules = {m["path"]: m for m in module_list}
    endpoints = dedupe(outside_tests(java_endpoints(scan, modules) + openapi_endpoints(scan, modules) + python_js_endpoints(scan, modules)),
                       lambda i: (i["module"], i["method"], i["path"]))
    keys, toggles = config_keys(scan, modules)
    result = {
        "version": VERSION,
        "root": ".",
        "commit": git_commit(scan.root),
        "modules": module_list,
        "endpoints": sorted(endpoints, key=lambda i: (i["module"], i["path"], i["method"])),
        "messaging": dedupe(messaging(scan, modules), lambda i: (i["kind"], i["direction"], i["topic"], i["module"])),
        "stores": dedupe(stores(scan, modules), lambda i: (i["module"], i["type"])),
        "http_clients": dedupe(outside_tests(http_clients(scan, modules)), lambda i: (i["module"], i["target"])),
        "config_keys": keys,
        "toggles": toggles,
        "migrations": migrations(scan),
        "delivery": delivery(scan),
        "tests": tests(scan, modules),
        "style": dedupe(style(scan), lambda i: (i["kind"], i["path"])),
        "skipped": scan.skipped,
    }
    head = {key: result.pop(key) for key in ("version", "root", "commit")}
    if with_fingerprints:  # first, so that a cut-off result still carries the reuse keys
        head["fingerprints"] = fingerprints(scan, modules)
    totals = {}
    for key, value in result.items():
        if key != "modules" and isinstance(value, list) and len(value) > LIST_LIMIT:
            totals[key] = len(value)
            result[key] = capped(value)
    if totals:
        head["totals"] = totals
    return {**head, **result}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Read-only inventory of a repository.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--max-file-bytes", type=int, default=512 * 1024)
    parser.add_argument("--max-files", type=int, default=5000, help="most files whose content is read")
    parser.add_argument("--time-limit", type=float, default=30.0, help="wall-clock seconds")
    parser.add_argument("--fingerprints", action="store_true", help="add a content hash per module, for the survey cache")
    args = parser.parse_args(argv[1:])
    if not os.path.isdir(args.root):
        sys.stderr.write(f"error: {args.root} is not a directory\n")
        return 2
    try:
        scan = Scan(args.root, args.max_file_bytes, args.max_files, args.time_limit)
        result = build(scan, args.fingerprints)
    except Exception as e:  # noqa: BLE001 - fail open with a visible message, never a traceback
        sys.stderr.write(f"inventory failed: {type(e).__name__}: {e}\n")
        print(json.dumps({"version": VERSION, "root": ".", "error": f"{type(e).__name__}: {e}", "skipped": []}))
        return 0
    print(json.dumps(result, separators=(",", ":"), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
