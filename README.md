# Proofline

**Can RC2 ship?** A refund test passed. Follow its evidence and you find that the runner tested RC1. Proofline gives a release lead the test, run and exact artifact behind each acceptance decision, plus the release scopes that depend on it.

[Watch the 100-second demo](https://chenkaitech.github.io/proofline/index.html) · [Local recording](demo/proofline.mp4) · [Read the experiment](experiments/protocol.md) · [Inspect the Cypher](queries/review.cypher)

## Try the release review

Clone the repository, open its root in a terminal and use an environment with Python 3.12. The demo runs locally with one runtime dependency. The bundled graph opens immediately.

```sh
python -m pip install -r requirements.txt
python proofline.py review
python proofline.py desk
```

The review desk opens in your browser. Select **C1**, open **JUnit**, then **Evidence**. Run 101 passed against RC1. Under **Scope impact**, Refunds appears beneath two separate release scopes. Click **Import JUnit report**. Run 103 passed against the exact RC2 artifact. C1 changes from STALE to VERIFIED. Refunds and Support desk become READY. Customer payments and the December launch stay on HOLD because a redelivered event still posts twice. Select **C2 → JUnit** to inspect that failure.

The desk makes a disposable copy of the supplied graph for each session. Close it with Ctrl+C. To keep edits across sessions, use the CLI flow below.

## Rebuild, update and reopen

```sh
python proofline.py --store work/review.rl rebuild
python proofline.py --store work/review.rl import-report reports/103.json
python proofline.py --store work/review.rl review
```

Each command runs in a new process. Rebuilding takes an unused path. Reimporting the identical run is safe. A conflicting run ID or a mismatched digest rejects the import. Choose another question, for example **which scopes depend on receipt totals?**

```sh
python proofline.py impact sample.test_checkout.test_receipt
```

**Change exactly one relationship.** After importing run 103, suppose Support desk also takes responsibility for handling redelivered events. Attach the existing C2 check to that scope on the working copy. The scope moves from READY to HOLD while every test result stays the same.

```sh
python proofline.py --store work/review.rl scope "Support desk"
python proofline.py --store work/review.rl include-check "Support desk" C2
python proofline.py --store work/review.rl review
```

For JSON output put `--json` before the subcommand. To inspect the stored graph directly, open `store/checkout.rl` with the embedded Python client. This example returns matching Relate paths.

```python
import relate
with relate.connect("store/checkout.rl", read_only=True) as db:
    result = db.execute("""
        MATCH p=(:Check {id:'C1'})-[:TESTED_BY]->(:Test)
                 -[:OBSERVED_IN]->(:Run)-[:TESTED_BUILD]->(:Build)
        RETURN p
    """)
    print(result.graph().relationships)
```

## How Proofline uses Relate

Proofline embeds **relate-db 1.5.0** in Python. The graph lives in a **single-file store**, [store/checkout.rl](store/checkout.rl), so a reviewer can open the exact starting state or carry one file to a disconnected machine. A transaction imports the run, the observed outcomes and the tested artifact together. Parameterized Cypher returns evidence rows and traverses arbitrarily nested release scopes. [Relate installation](https://relatedb.ai/docs/get-started/install/) · [Embedded Python client](https://relatedb.ai/docs/guides/embed/python/)

```text
(Scope) ──INCLUDES──► (Scope or Check)
(Check) ──TESTED_BY──► (Test) ──OBSERVED_IN {outcome}──► (Run) ──TESTED_BUILD──► (Build)
```

The release policy selects the highest numbered observation **on the target artifact** for each mapped test. A skip or failure supersedes an earlier pass on that artifact. A result from another build explains a stale check. A test with no observations has missing evidence. A scope is ready only when every reachable check is verified. The catalog maps one required test per check and forms an acyclic scope hierarchy with shared sub-scopes.

## Evidence and comparison

The two checkout modules, acceptance catalog and tests were written for this entry. The intentionally faulty RC2 counts a redelivered event twice. The bundled XML comes from actually running pytest. Each project-defined manifest records the exact SHA-256 of the tested single-file module and its JUnit report. These local fixtures demonstrate provenance supplied by a trusted runner. A production pipeline would need to supply its own trusted build identity and run ordering.

| Check | Initial graph | After run 103 |
| --- | --- | --- |
| C1 · Round a partial refund | STALE · RC1 pass | VERIFIED · RC2 pass |
| C2 · Post a redelivery once | FAILED · RC2 | FAILED · RC2 |
| C3 · Preserve the receipt total | VERIFIED · RC2 | VERIFIED · RC2 |

Run the paired SQLite and Relate experiment with `python experiments/compare.py`. Both engines receive the same records and use the same policy. The comparison includes actual evidence paths, repeated imports, a skipped rerun, missing history, digest rejection and a new parent scope. Inspect the [SQL](queries/impact.sql), [Cypher](queries/impact.cypher) and [measured output](experiments/actual.json).

To regenerate the original reports, install `pytest==9.0.3` and run `python sample/capture.py`. Run 102 intentionally contains one failing and one passing test. Capture removes host identity, timing and process-specific assertion detail, then hashes the resulting XML.

## Credits and disclosures

This project began on December 6, 2026. The application, sample checkout code, tests, manifests, queries, review desk and demonstration were created during the contest. No earlier project code or third-party dataset was imported. Relate is the embedded graph engine (Apache-2.0). SQLite through Python's standard library supplies the comparison, and pytest generates the JUnit reports. The recording uses Chromium browser automation, FFmpeg and local English speech synthesis. Codex assisted substantially with project selection, implementation, experiments, documentation, narration and recording. The running project uses no model, account, API key or paid service.
