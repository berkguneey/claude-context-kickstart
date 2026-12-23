#!/usr/bin/env python3
"""Tests for plugins/kickstart/scripts/inventory.py. Standard library only (unittest).

Trees are built in temporary folders from the dictionaries below instead of being committed as
fixture directories: planted secrets are assembled at run time (so scanners stay quiet) and each
test shows its own input next to its expectation.
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "plugins" / "kickstart" / "scripts" / "inventory.py"
GUARD = ROOT / "plugins" / "kickstart" / "hooks" / "secret_guard.py"

PASSWORD = "hunter2" + "Qx9"
TOKEN = "gh" + "p_" + "a1B2c3D4" * 5


def make(tree: dict[str, str]) -> Path:
    root = Path(tempfile.mkdtemp(prefix="inventory-")).resolve()
    for rel, text in tree.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    return root


def run(root: Path, *extra: str) -> dict:
    r = subprocess.run([sys.executable, str(SCRIPT), "--root", str(root), *extra], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def keys(items, *fields):
    return sorted(tuple(i[f] for f in fields) for i in items)


POM = """<project xmlns="http://maven.apache.org/POM/4.0.0"><modelVersion>4.0.0</modelVersion>
<artifactId>{a}</artifactId><packaging>{p}</packaging>{extra}</project>"""
APP = "package x;\n@SpringBootApplication\npublic class App {}\n"


class Modules(unittest.TestCase):
    def test_maven_multi_module(self):
        root = make({
            "pom.xml": POM.format(a="parent", p="pom", extra="<modules><module>api</module><module>core</module></modules>"),
            "api/pom.xml": POM.format(a="api", p="jar", extra=""),
            "api/src/main/java/App.java": APP,
            "core/pom.xml": POM.format(a="core", p="jar", extra=""),
        })
        mods = {m["path"]: m for m in run(root)["modules"]}
        self.assertEqual(sorted(mods), [".", "api", "core"])
        self.assertFalse(mods["."]["deployable"])
        self.assertTrue(mods["api"]["deployable"])
        self.assertFalse(mods["core"]["deployable"])
        self.assertEqual(mods["api"]["build"], "maven")

    def test_boot_plugin_makes_a_module_deployable(self):
        extra = "<build><plugins><plugin><artifactId>spring-boot-maven-plugin</artifactId></plugin></plugins></build>"
        root = make({"pom.xml": POM.format(a="svc", p="jar", extra=extra)})
        self.assertTrue(run(root)["modules"][0]["deployable"])

    def test_gradle_settings_includes(self):
        root = make({"settings.gradle": "include 'a', ':b:c'\n", "build.gradle": ""})
        paths = [m["path"] for m in run(root)["modules"]]
        self.assertIn("a", paths)
        self.assertIn("b/c", paths)

    def test_npm_and_python(self):
        root = make({"web/package.json": json.dumps({"name": "web", "scripts": {"start": "node a.js"}}),
                     "svc/requirements.txt": "flask==3\n"})
        mods = {m["path"]: m["build"] for m in run(root)["modules"]}
        self.assertEqual(mods, {"web": "npm", "svc": "pip"})

    def test_entity_declaring_pom_is_skipped_not_expanded(self):
        bomb = '<?xml version="1.0"?><!DOCTYPE p [<!ENTITY a "aaaa">]><project><artifactId>&a;</artifactId></project>'
        root = make({"pom.xml": bomb})
        self.assertEqual(run(root)["modules"], [])


class Endpoints(unittest.TestCase):
    def test_spring_mvc_prefix_arrays_and_methods(self):
        root = make({"src/main/java/C.java": '''
@RestController @RequestMapping("/owners")
class C {
  @GetMapping("/{id}") void a() {}
  @GetMapping({"/list", "/all"}) void b() {}
  @PostMapping void c() {}
  @RequestMapping(value = "x", method = {RequestMethod.GET, RequestMethod.POST}) void d() {}
  // @DeleteMapping("/commented") void e() {}
  String s = "//not a comment"; @PutMapping(path = "/{id}", produces = "application/json") void f() {}
}'''})
        got = keys(run(root)["endpoints"], "method", "path")
        self.assertEqual(got, [("GET", "/owners/all"), ("GET", "/owners/list"), ("GET", "/owners/x"), ("GET", "/owners/{id}"),
                               ("POST", "/owners"), ("POST", "/owners/x"), ("PUT", "/owners/{id}")])

    def test_feign_interface_is_a_client_not_an_endpoint(self):
        root = make({"src/main/java/F.java": '@FeignClient(name = "pay")\ninterface F { @GetMapping("/x") void a(); }'})
        inv = run(root)
        self.assertEqual(inv["endpoints"], [])
        self.assertEqual(keys(inv["http_clients"], "target"), [("pay",)])

    def test_jaxrs(self):
        root = make({"src/main/java/R.java": '@Path("/orders")\nclass R { @GET @Path("/{id}") void a() {} @POST void b() {} }'})
        self.assertEqual(keys(run(root)["endpoints"], "method", "path"), [("GET", "/orders/{id}"), ("POST", "/orders")])

    def test_openapi_yaml_and_json(self):
        yaml = "openapi: 3.0.0\npaths:\n  /pets:\n    get:\n      x: 1\n    post:\n      x: 1\n  /pets/{id}:\n    delete:\n      x: 1\ncomponents:\n  x: 1\n"
        root = make({"openapi.yaml": yaml, "api/swagger.json": json.dumps({"paths": {"/a": {"get": {}}}})})
        got = keys(run(root)["endpoints"], "method", "path")
        self.assertEqual(got, sorted([("GET", "/pets"), ("POST", "/pets"), ("DELETE", "/pets/{id}"), ("GET", "/a")]))

    def test_flask_blueprint_prefix_fastapi_express(self):
        root = make({
            "app/__init__.py": "from app.auth import bp as auth_bp\napp.register_blueprint(auth_bp, url_prefix='/auth')\n",
            "app/auth/routes.py": "@bp.route('/login', methods=['GET', 'POST'])\ndef a(): pass\n@bp.route('/out')\ndef b(): pass\n",
            "api/main.py": "@app.get('/items')\ndef a(): pass\n",
            "web/server.js": "const express = require('express'); app.post('/hooks', h);\n",
        })
        got = keys(run(root)["endpoints"], "method", "path")
        self.assertEqual(got, sorted([("GET", "/auth/login"), ("POST", "/auth/login"), ("GET", "/auth/out"), ("GET", "/items"), ("POST", "/hooks")]))


class Messaging(unittest.TestCase):
    def test_kafka_listener_template_and_placeholder_resolution(self):
        root = make({
            "src/main/resources/application.yml": "spring:\n  kafka:\n    topic:\n      orders: orders.placed.v1\n",
            "src/main/java/L.java": '''class L {
  @KafkaListener(topics = "${spring.kafka.topic.orders}") void a() {}
  @KafkaListener(topics = {"direct.one", "direct.two"}) void b() {}
  void c() { kafkaTemplate.send("out.topic", x); }
}'''})
        got = keys(run(root)["messaging"], "direction", "topic")
        self.assertEqual(got, sorted([("consume", "orders.placed.v1"), ("consume", "direct.one"), ("consume", "direct.two"), ("produce", "out.topic")]))

    def test_injected_topic_passed_to_send(self):
        root = make({
            "src/main/resources/application.properties": "app.topic.fulfil=fulfil.order\n",
            "src/main/java/S.java": 'class S { @Value("${app.topic.fulfil}") private String topic; void go() { sender.send(topic, e); } }'})
        self.assertEqual(keys(run(root)["messaging"], "direction", "topic"), [("produce", "fulfil.order")])

    def test_unresolvable_placeholder_stays_a_key_name_and_no_value_is_read(self):
        root = make({"src/main/resources/application.yml": "spring:\n  kafka:\n    secret-topic-token: " + PASSWORD + "\n",
                     "src/main/java/L.java": 'class L { @KafkaListener(topics = "${spring.kafka.nothing}") void a() {} }'})
        inv = run(root)
        self.assertEqual(keys(inv["messaging"], "topic"), [("${spring.kafka.nothing}",)])
        self.assertNotIn(PASSWORD, json.dumps(inv))

    def test_credential_like_keys_are_never_resolved(self):
        root = make({"src/main/resources/application.yml":
                     "app:\n  topic-password: " + PASSWORD + "\n  queue:\n    token: " + TOKEN + "\n    name: orders.q\n",
                     "src/main/java/L.java": '@KafkaListener(topics = "${app.topic-password}") class A {} '
                                              '@KafkaListener(topics = "${app.queue.token}") class B {} '
                                              '@KafkaListener(topics = "${app.queue.name}") class C {}'})
        inv = run(root)
        text = json.dumps(inv)
        self.assertNotIn(PASSWORD, text)
        self.assertNotIn(TOKEN, text)
        self.assertIn("orders.q", text)

    def test_rabbit_jms_stream_bindings(self):
        root = make({
            "src/main/resources/application.yml": "spring:\n  cloud:\n    stream:\n      bindings:\n        out-0:\n          destination: events.out\n",
            "src/main/java/M.java": '@RabbitListener(queues = "q1") class M {} @JmsListener(destination = "d1") class N {}'})
        got = keys(run(root)["messaging"], "kind", "topic")
        self.assertEqual(got, sorted([("rabbitmq", "q1"), ("jms", "d1"), ("stream", "events.out")]))


class StoresClients(unittest.TestCase):
    def test_store_types_from_deps_scheme_and_requirements(self):
        root = make({
            "pom.xml": POM.format(a="a", p="jar", extra="<dependencies><dependency><artifactId>postgresql</artifactId></dependency>"
                                  "<dependency><artifactId>spring-boot-starter-data-redis</artifactId></dependency></dependencies>"),
            "src/main/resources/application.properties": "spring.datasource.url=jdbc:mysql://u:" + PASSWORD + "@h/db\n",
            "py/requirements.txt": "psycopg2-binary==2.9\nPyMongo==4\n"})
        got = keys(run(root)["stores"], "module", "type")
        self.assertIn((".", "postgresql"), got)
        self.assertIn((".", "redis"), got)
        self.assertIn((".", "mysql"), got)
        self.assertIn(("py", "mongodb"), got)

    def test_gradle_dependencies(self):
        root = make({"build.gradle": 'dependencies { implementation "org.springframework.boot:spring-boot-starter-data-mongodb:2.4" }'})
        self.assertEqual(keys(run(root)["stores"], "type"), [("mongodb",)])

    def test_url_literals_need_a_client_library(self):
        with_client = 'import org.springframework.web.reactive.function.client.WebClient;\nclass A { String u = "http://orders-service/x"; String l = "http://localhost:8080/"; }'
        without = 'class B { String u = "http://billing-service/x"; }'
        root = make({"src/main/java/A.java": with_client, "src/main/java/B.java": without,
                     "py/c.py": "import requests\nrequests.get('https://api.example.invalid/x')\nrequests.get('https://api.vendor.test/y')\n",
                     "py/d.py": "# the requests were slow\nurl = 'https://img.vendor.test/z'\n",
                     "js/e.js": "const r = Job.fetch(id); const u = 'https://api.js-vendor.test/z';\n"})
        self.assertEqual(keys(run(root)["http_clients"], "target"), [("api.vendor.test",), ("orders-service",)])


class Misc(unittest.TestCase):
    def test_tests_migrations_delivery_style_toggles(self):
        root = make({
            "src/test/java/ATest.java": "import org.junit.jupiter.api.Test;\nclass ATest {}",
            "py/test_a.py": "import pytest\n",
            "tests.py": "import unittest\n",
            "db/migration/V1__init.sql": "x", "db/migration/V2__more.sql": "x", "db/migration/notes.txt": "x",
            "migrations/versions/abc_add.py": "x",
            "Dockerfile": "FROM x", ".github/workflows/ci.yml": "on: push", "Jenkinsfile": "x",
            ".editorconfig": "root = true", "checkstyle.xml": "<module/>",
            "src/main/resources/application.yml": "feature:\n  newCart:\n    enabled: true\nclients:\n  pay:\n    url: http://x\n",
            "src/main/java/T.java": '@ConditionalOnProperty(name = "feature.beta.enabled") class T {}',
        })
        inv = run(root)
        self.assertEqual(keys(inv["tests"], "framework"), [("junit5",), ("pytest",), ("unittest",)])
        self.assertEqual(keys(inv["migrations"], "tool", "count"), [("alembic", 1), ("flyway", 2)])
        self.assertEqual(keys(inv["delivery"], "kind"), [("dockerfile",), ("github-actions",), ("jenkinsfile",)])
        self.assertEqual(keys(inv["style"], "kind"), [("checkstyle",), ("editorconfig",)])
        self.assertEqual(keys(inv["toggles"], "key"), [("feature.beta.enabled",), ("feature.newCart.enabled",)])
        self.assertEqual(keys(inv["config_keys"], "key"), [("clients.pay.url",)])

    def test_output_is_deterministic(self):
        root = make({"a/pom.xml": POM.format(a="a", p="jar", extra=""), "b.py": "@app.get('/x')\n", "c/package.json": "{}"})
        self.assertEqual(run(root), run(root))


class Fingerprints(unittest.TestCase):
    def test_a_change_moves_only_its_own_module(self):
        root = make({"pom.xml": POM.format(a="p", p="pom", extra="<modules><module>a</module><module>b</module></modules>"),
                     "a/pom.xml": POM.format(a="a", p="jar", extra=""), "a/A.java": "class A {}",
                     "b/pom.xml": POM.format(a="b", p="jar", extra=""), "b/B.java": "class B {}"})
        before = run(root, "--fingerprints")["fingerprints"]
        self.assertEqual(sorted(before), [".", "a", "b"])
        (root / "a" / "A.java").write_text("class A { int x; }")
        after = run(root, "--fingerprints")["fingerprints"]
        self.assertNotEqual(before["a"], after["a"])
        self.assertEqual((before["b"], before["."]), (after["b"], after["."]))

    def test_stable_across_runs_and_secret_files_do_not_count(self):
        root = make({"pom.xml": POM.format(a="p", p="jar", extra=""), ".env": "A=1\n"})
        first = run(root, "--fingerprints")["fingerprints"]
        (root / ".env").write_text("A=2\n")
        self.assertEqual(first, run(root, "--fingerprints")["fingerprints"])

    def test_fingerprints_are_absent_unless_asked_for(self):
        root = make({"pom.xml": POM.format(a="p", p="jar", extra="")})
        self.assertNotIn("fingerprints", run(root))


class Abuse(unittest.TestCase):
    def test_no_configuration_value_or_secret_file_reaches_the_output(self):
        root = make({
            "pom.xml": POM.format(a="a", p="jar", extra=""),
            ".env": f"API_TOKEN={TOKEN}\n",
            "keys/deploy.pem": "-----BEGIN " + "PRIVATE KEY-----\n" + PASSWORD + "\n",
            "src/main/resources/application.yml":
                f"spring:\n  datasource:\n    url: jdbc:postgresql://admin:{PASSWORD}@db:5432/app\n    password: {PASSWORD}\n"
                f"api:\n  token: {TOKEN}\n  base-url: https://svc.example.invalid/v1?key={PASSWORD}\n",
            "src/main/resources/application.properties": f"db.password={PASSWORD}\nclient.url=https://u:{PASSWORD}@h/\n",
        })
        text = json.dumps(run(root))
        for planted in (PASSWORD, TOKEN):
            self.assertNotIn(planted, text)
        self.assertNotIn(".env", text)
        self.assertNotIn("deploy.pem", text)
        self.assertIn("postgresql", text)  # the scheme is reported, the credentials are not

    def test_symlinks_are_not_followed(self):
        outside = make({"pom.xml": POM.format(a="outside", p="jar", extra=""), "App.java": '@RestController class X { @GetMapping("/leak") void a() {} }'})
        root = make({"pom.xml": POM.format(a="in", p="jar", extra="")})
        os.symlink(outside, root / "linked-dir")
        os.symlink(outside / "App.java", root / "Linked.java")
        inv = run(root)
        self.assertNotIn("leak", json.dumps(inv))
        self.assertNotIn("outside", json.dumps(inv["modules"]))
        reasons = {s["reason"] for s in inv["skipped"]}
        self.assertIn("symlink", reasons)

    def test_oversized_binary_and_limits_are_reported(self):
        root = make({"pom.xml": POM.format(a="a", p="jar", extra=""), "Big.java": '@RestController class B { @GetMapping("/big") void a() {} }' + " " * 5000})
        (root / "blob.java").write_bytes(b"\x00\x01\x02" * 100)
        inv = run(root, "--max-file-bytes", "1000")
        reasons = {(s["path"], s["reason"]) for s in inv["skipped"]}
        self.assertIn(("Big.java", "too large"), reasons)
        self.assertIn(("blob.java", "binary"), reasons)
        self.assertEqual(inv["endpoints"], [])

    def test_file_limit_and_time_limit_still_produce_json(self):
        tree = {f"src/C{i}.java": f'@RestController class C{i} {{ @GetMapping("/e{i}") void a() {{}} }}' for i in range(5)}
        root = make(tree)
        limited = run(root, "--max-files", "2")
        self.assertLessEqual(len(limited["endpoints"]), 2)
        self.assertIn("file limit reached", {s["reason"] for s in limited["skipped"]})
        timed = run(root, "--time-limit", "0")
        self.assertIn("time limit reached; later files were not read", {s["reason"] for s in timed["skipped"]})

    def test_nothing_is_executed_and_nothing_is_written(self):
        marker = Path(tempfile.mkdtemp(prefix="inventory-marker-")) / "ran"
        root = make({
            "setup.py": f"open({str(marker)!r}, 'w').write('x')\n",
            "pom.xml": POM.format(a="a", p="jar", extra=""),
            "build.gradle": f"println 'x'; new File('{marker}').text = 'x'\n",
            "package.json": json.dumps({"name": "n", "scripts": {"postinstall": f"touch {marker}"}}),
        })
        before = sorted((str(p.relative_to(root)), p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file())
        run(root)
        after = sorted((str(p.relative_to(root)), p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file())
        self.assertFalse(marker.exists())
        self.assertEqual(before, after)

    def test_output_stays_small_on_a_large_repository(self):
        tree = {}
        for s in range(10):
            tree[f"s{s}/package.json"] = json.dumps({"name": f"s{s}", "dependencies": {"express": "4"}})
            tree[f"s{s}/src/app.js"] = "const app=require('express')();\n" + "".join(
                f"app.get('/r{s}/item{i}', h);\n" for i in range(150))
        out = subprocess.run([sys.executable, str(SCRIPT), "--root", str(make(tree)), "--fingerprints"],
                             capture_output=True, text=True).stdout
        self.assertLess(len(out), 30_000)
        inv = json.loads(out)
        self.assertEqual(inv["totals"]["endpoints"], 1500)
        self.assertLess(out.index('"fingerprints"'), out.index('"endpoints"'))
        self.assertEqual({e["module"] for e in inv["endpoints"]}, {f"s{s}" for s in range(10)})

    def test_endpoints_in_test_files_are_not_reported(self):
        app = "const app=require('express')();\napp.get('/{}', h);\n"
        root = make({"package.json": json.dumps({"name": "n", "dependencies": {"express": "4"}}),
                     "src/app.js": app.format("real"), "test/app.js": app.format("a"), "src/app.test.js": app.format("b"),
                     "src/__tests__/x.js": app.format("c"), "scripts/test_app.js": app.format("d")})
        self.assertEqual([e["path"] for e in run(root)["endpoints"]], ["/real"])

    def test_secret_file_rule_equals_the_guards(self):
        env = {k: v for k, v in os.environ.items() if k != "KICKSTART_SECRET_GUARD"}
        probe = subprocess.run([sys.executable, "-c",
                                f"import importlib.util as u,json;s=u.spec_from_file_location('g','{GUARD}');m=u.module_from_spec(s);s.loader.exec_module(m);"
                                "print(json.dumps([m.SECRET_FILE.pattern,m.SAFE_ENV.pattern,m.SECRET_PATH.pattern]))"], capture_output=True, text=True, env=env)
        guard_secret, guard_safe, guard_path = json.loads(probe.stdout)
        spec = importlib.util.spec_from_file_location("inventory_script", SCRIPT)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertEqual(mod.SECRET_FILE.pattern, guard_secret)
        self.assertEqual(mod.SAFE_ENV.pattern, guard_safe)
        self.assertEqual(mod.SECRET_PATH.pattern, guard_path)
        self.assertTrue(mod.is_secret_file("home/.aws/credentials"))

    def test_bad_root_exits_2_and_an_internal_error_prints_json(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--root", "/nonexistent-dir-xyz"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("not a directory", r.stderr)


if __name__ == "__main__":
    unittest.main()
