"""Proofline release evidence review. Run python proofline.py --help."""
import argparse
import hashlib
import json
import os
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import relate

ROOT = Path(__file__).resolve().parent
CAT = json.loads((ROOT / "data/catalog.json").read_text(encoding="utf-8"))
SAMPLE = ROOT / "store" / "checkout.rl"


def query(name):
    return (ROOT / "queries" / name).read_text(encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def artifact(build):
    if build not in CAT["builds"]:
        raise ValueError(f"Unknown build {build!r}")
    return sha(ROOT / "sample" / (build + ".py"))


def read_report(path):
    meta = json.loads(path.read_text(encoding="utf-8"))
    if type(meta["run"]) is not int or meta["run"] <= 0:
        raise ValueError("Expected a positive, monotonically assigned run number")
    if artifact(meta["build"]) != meta["artifact_sha256"]:
        raise ValueError("Build artifact digest mismatch")
    if Path(meta["junit"]).name != meta["junit"]:
        raise ValueError("Expected a sibling JUnit file")
    xml = path.with_name(meta["junit"])
    if sha(xml) != meta["report_sha256"]:
        raise ValueError("JUnit digest mismatch")
    root = ET.parse(xml).getroot()
    cases = {}
    known = {row[2] for row in CAT["checks"]}
    for case in root.iter("testcase"):
        test = case.attrib["classname"] + "." + case.attrib["name"]
        if test not in known or test in cases:
            raise ValueError(f"Unknown or duplicate test case {test}")
        outcome = "pass"
        for tag, value in [("failure", "fail"), ("error", "error"), ("skipped", "skip")]:
            if case.find(tag) is not None:
                outcome = value
                break
        cases[test] = outcome
    if not cases:
        raise ValueError("Empty JUnit report")
    return meta, cases


def load_report(db, path):
    meta, cases = read_report(path)
    old = db.execute("MATCH (r:Run {id:$run})-[:TESTED_BUILD]->(b:Build) RETURN r.digest AS digest, b.id AS build", meta).fetchone()
    if old:
        if old["digest"] == meta["report_sha256"] and old["build"] == meta["build"]:
            return False
        raise ValueError(f"Conflicting evidence for run {meta['run']}")
    build = db.execute("MATCH (b:Build {id:$build}) RETURN b.sha AS sha", meta).fetchone()
    if not build or build["sha"] != meta["artifact_sha256"]:
        raise ValueError("Stored build identity differs from the supplied artifact")
    db.execute("MATCH (b:Build {id:$build}) CREATE (:Run {id:$run, digest:$report_sha256})-[:TESTED_BUILD]->(b)", meta)
    for test, outcome in cases.items():
        db.execute("MATCH (t:Test {id:$test}), (r:Run {id:$run}) CREATE (t)-[:OBSERVED_IN {outcome:$outcome}]->(r)",
                   {"test": test, "run": meta["run"], "outcome": outcome})
    return True


def seed(db):
    for build in CAT["builds"]:
        db.execute("CREATE (:Build {id:$id, sha:$sha})", {"id": build, "sha": artifact(build)})
    for scope in CAT["scopes"]:
        db.execute("CREATE (:Scope {id:$id})", {"id": scope})
    for ident, title, test in CAT["checks"]:
        db.execute("MERGE (t:Test {id:$test}) CREATE (:Check {id:$id, title:$title})-[:TESTED_BY]->(t)",
                   {"id": ident, "title": title, "test": test})
    for parent, child in CAT["includes"]:
        db.execute("MATCH (a:Scope {id:$parent}), (b {id:$child}) CREATE (a)-[:INCLUDES]->(b)", {"parent": parent, "child": child})
    for run in CAT["seed"]:
        load_report(db, ROOT / "reports" / f"{run}.json")


def review(db, build):
    artifact(build)
    return [dict(row) for row in db.execute(query("review.cypher"), {"build": build})]


def impact(db, test):
    return sorted(row["path"] for row in db.execute(query("impact.cypher"), {"test": test}))


def write_store(path, report=None):
    if path.suffix != ".rl":
        raise ValueError("Choose a .rl single-file store")
    path.parent.mkdir(parents=True, exist_ok=True)
    if report is None:
        if path.exists():
            raise ValueError("Rebuild requires a new store path")
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            staged = Path(tmp) / "seed.rl"
            with relate.connect(str(staged)) as db:
                db.autocommit = False
                seed(db)
                db.commit()
            # Publish a complete snapshot only if the destination is still free.
            os.link(staged, path)
        return
    if not path.is_file():
        raise ValueError("Import requires an existing store")
    if path.resolve() == SAMPLE.resolve():
        raise ValueError("Use a working copy of the bundled graph (see README)")
    with relate.connect(str(path)) as db:
        db.autocommit = False
        load_report(db, report)
        db.commit()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", type=Path, default=SAMPLE)
    parser.add_argument("--json", action="store_true")
    sub = parser.add_subparsers(dest="action", required=True)
    inspect = sub.add_parser("review", help="Review a candidate build")
    inspect.add_argument("--build", default=CAT["candidate"])
    sub.add_parser("rebuild", help="Build a new .rl file from reports 101 and 102")
    ingest = sub.add_parser("import-report", help="Import a JUnit manifest and review the candidate")
    ingest.add_argument("manifest", type=Path)
    paths = sub.add_parser("impact", help="Follow a test back to every enclosing scope")
    paths.add_argument("test")
    sub.add_parser("desk", help="Open an interactive local review in your browser")
    args = parser.parse_args()
    if args.action == "desk":
        from desk import serve
        serve(args.store)
        return
    if args.action == "rebuild":
        write_store(args.store)
    elif args.action == "import-report":
        write_store(args.store, args.manifest)
    with relate.connect(str(args.store), read_only=True) as db:
        if args.action == "impact":
            paths = impact(db, args.test)
            print(json.dumps(paths, indent=2) if args.json else "\n".join(" > ".join(p) for p in paths))
            return
        build = getattr(args, "build", CAT["candidate"])
        rows = review(db, build)
        if args.json:
            print(json.dumps(rows, indent=2))
            return
        pending = sum(r["status"] != "VERIFIED" for r in rows)
        print(f"{build.upper()}  |  {'HOLD' if pending else 'READY'}  |  {pending} of {len(rows)} checks lack passing evidence")
        for r in rows:
            print(f"{r['id']}  {r['status']:<8}  {r['title']}")
            print(f"    {r['test']} -> run {r['run']} -> {r['build']} ({r['outcome']})")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, ET.ParseError, relate.Error) as exc:
        sys.exit(str(exc))
