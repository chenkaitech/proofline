"""Run both engines on identical records. Emit the measured answer as JSON."""
import json
import argparse
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import proofline as app


def baseline(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    if db.execute("SELECT name FROM sqlite_master WHERE name='checks'").fetchone():
        return db
    db.executescript("""
        CREATE TABLE builds(id TEXT PRIMARY KEY, sha TEXT);
        CREATE TABLE checks(id TEXT PRIMARY KEY, title TEXT, test TEXT);
        CREATE TABLE includes(parent TEXT, child TEXT, PRIMARY KEY(parent, child));
        CREATE TABLE runs(id INTEGER PRIMARY KEY, build TEXT, digest TEXT);
        CREATE TABLE evidence(test TEXT, run INTEGER, outcome TEXT, PRIMARY KEY(test,run));
    """)
    db.executemany("INSERT INTO builds VALUES (?,?)", [(b, app.artifact(b)) for b in app.CAT["builds"]])
    db.executemany("INSERT INTO checks VALUES (?,?,?)", app.CAT["checks"])
    db.executemany("INSERT INTO includes VALUES (?,?)", app.CAT["includes"])
    for n in app.CAT["seed"]:
        ingest(db, ROOT / "reports" / f"{n}.json")
    return db


def ingest(db, manifest):
    meta, cases = app.read_report(manifest)
    with db:
        old = db.execute("SELECT build, digest FROM runs WHERE id=?", (meta["run"],)).fetchone()
        if old:
            if tuple(old) != (meta["build"], meta["report_sha256"]):
                raise ValueError("Conflicting evidence")
            return
        db.execute("INSERT INTO runs VALUES (?,?,?)", (meta["run"], meta["build"], meta["report_sha256"]))
        db.executemany("INSERT INTO evidence VALUES (?,?,?)", [(k, meta["run"], v) for k, v in cases.items()])


def process(store, *args):
    return subprocess.run([sys.executable, str(ROOT / "proofline.py"), "--store", str(store), "--json", *args],
                          capture_output=True, text=True)


def cli(store, *args):
    run = process(store, *args)
    if run.returncode:
        raise RuntimeError(run.stderr)
    return json.loads(run.stdout)


def main():
    sql = baseline()
    test = app.CAT["checks"][0][2]
    with tempfile.TemporaryDirectory() as tmp:
        store = Path(tmp) / "judge.rl"
        before = cli(store, "rebuild")
        def compare(rows, statuses):
            reference = [dict(r) for r in sql.execute(app.query("review.sql"), {"build":"rc2"})]
            assert reference == rows and [r["status"] for r in rows] == statuses
        compare(before, ["STALE", "FAILED", "VERIFIED"])
        manifest = ROOT / "reports/103.json"
        ingest(sql, manifest)
        after = cli(store, "import-report", str(manifest))
        compare(after, ["VERIFIED", "FAILED", "VERIFIED"])
        assert before[1:] == after[1:]
        assert cli(store, "review") == cli(store, "import-report", str(manifest)) == after
        ingest(sql, manifest)
        compare(after, ["VERIFIED", "FAILED", "VERIFIED"])
        def compare_routes():
            graph = cli(store, "impact", test)
            relational = sorted(json.loads(r[0])[::-1] for r in sql.execute(app.query("impact.sql"), {"test":test}))
            assert graph == relational
            return graph
        paths = compare_routes()
        assert len(paths) == 5 and sum(p[0] == "December launch" for p in paths) == 2
        with app.relate.connect(str(store)) as db:
            db.execute("MATCH (s:Scope {id:'Refunds'}) CREATE (:Scope {id:'Pilot'})-[:INCLUDES]->(s)")
        sql.execute("INSERT INTO includes VALUES ('Pilot','Refunds')")
        expanded = compare_routes()
        assert len(expanded) == 6 and [p for p in expanded if p not in paths] == [["Pilot","Refunds","C1",test]]
        scope = "Support desk"
        def compare_scope(graph):
            reachable = {r[0] for r in sql.execute("""
                WITH RECURSIVE reach(id) AS (
                  SELECT ? UNION SELECT i.child FROM includes i JOIN reach ON i.parent=reach.id
                ) SELECT checks.id FROM checks JOIN reach ON checks.id=reach.id
            """, (scope,))}
            checks = {r["id"]:r["status"] for r in sql.execute(app.query("review.sql"), {"build":"rc2"}) if r["id"] in reachable}
            gate = "READY" if all(v == "VERIFIED" for v in checks.values()) else "HOLD"
            assert graph == {"scope":scope, "gate":gate, "checks":checks}
            return gate
        scope_before = cli(store, "scope", scope)
        assert compare_scope(scope_before) == "READY"
        def edge_count():
            with app.relate.connect(str(store), read_only=True) as db:
                return db.execute("MATCH ()-[r]->() RETURN count(r) AS n").single()["n"]
        initial_edges = edge_count()
        sql.execute("INSERT INTO includes VALUES (?,?)", (scope, "C2"))
        scope_after = cli(store, "include-check", scope, "C2")
        assert compare_scope(scope_after) == "HOLD"
        assert cli(store, "include-check", scope, "C2") == scope_after
        assert edge_count() == initial_edges + 1 and cli(store,"review") == after
        # Challenge the ranking policy with a later skip, then a still later pass on an old build.
        for n, build, skip in [(104,"rc2",True),(105,"rc1",False)]:
            xml = Path(tmp) / f"{n}.xml"
            inner = "<skipped/>" if skip else ""
            xml.write_text(f'<testsuite><testcase classname="sample.test_checkout" name="test_partial_refund">{inner}</testcase></testsuite>')
            meta = {"run":n,"build":build,"artifact_sha256":app.artifact(build),"junit":xml.name,"report_sha256":app.sha(xml)}
            case = xml.with_suffix(".json")
            case.write_text(json.dumps(meta))
            ingest(sql, case)
            compare(cli(store,"import-report",str(case)), ["SKIPPED","FAILED","VERIFIED"])
        bad = dict(meta, artifact_sha256="0"*64)
        case.write_text(json.dumps(bad))
        assert process(store,"import-report",str(case)).returncode != 0
        compare(cli(store,"review"), ["SKIPPED","FAILED","VERIFIED"])
        # A build with no observation for a test should yield MISSING when all its history is removed.
        with app.relate.connect(str(store)) as db:
            db.execute("MATCH (:Test {id:$test})-[e:OBSERVED_IN]->() DELETE e", {"test":test})
        sql.execute("DELETE FROM evidence WHERE test=?", (test,))
        compare(cli(store,"review"), ["MISSING","FAILED","VERIFIED"])
        print(json.dumps({"before":before, "after":after, "impact":paths,"added_parent":expanded,
                          "single_scope_edge":{"before":scope_before,"after":scope_after,"net_edges":1,"evidence_unchanged":True},
                          "engines_equal":True, "separate_process_reopen":True,
                          "identical_retry":True,"later_skip_and_stale_pass":"SKIPPED",
                          "bad_digest_rejected":True,"no_history":"MISSING"}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sqlite", type=Path, help="Use a persistent SQLite baseline and print the candidate review")
    parser.add_argument("--import-report", type=Path, help="Import and refresh the SQLite review in one command")
    args = parser.parse_args()
    if args.sqlite:
        args.sqlite.parent.mkdir(parents=True, exist_ok=True)
        sql = baseline(args.sqlite)
        if args.import_report:
            ingest(sql, args.import_report)
        print(json.dumps([dict(row) for row in sql.execute(app.query("review.sql"), {"build":"rc2"})], indent=2))
        sql.close()
    elif args.import_report:
        parser.error("--import-report requires --sqlite")
    else:
        main()
