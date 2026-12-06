# Proofline

## Elevator pitch

A passing test can belong to yesterday's build. Trace each release check to the artifact it actually tested, then see which launch scopes one new report clears.

## What it does

A release lead is deciding whether to ship a checkout build. Run 101 passed the refund test on RC1. The candidate is RC2. Proofline shows the stale evidence, the exact run behind it, and the scopes that still depend on it. Import run 103 from RC2 and watch the refund check clear. Support can use its refund workflow. The full launch stays on hold because replaying one event still creates two ledger entries.

## How we built it

An embedded Relate single-file store connects scope membership, acceptance checks, tests, JUnit observations, runs and artifact digests. A parameterized Cypher review ranks evidence on the target build. A variable-length traversal returns every route from an enclosing scope to a selected test. The same refund behavior belongs to two different branches of the launch. Judges can inspect both routes, import a real captured report, or reopen the supplied file and ask their own question.

## What we learned

A properly joined SQLite query also catches the stale pass. Both approaches can refresh after one import. The graph earns its place when the reviewer changes the question from “did this build pass?” to “where does this evidence matter?” The Cypher query returns the full path through shared scopes directly. The paired SQLite version implements recursive traversal and constructs the path it returns. The project includes both queries and their outputs.

## Try it

Install the pinned Python dependency, run `python proofline.py review` and open `python proofline.py desk`. Select the refund check, inspect its report, then import run 103. The README also shows how to mutate a persistent working file, restart the program and query it.

For a second decision, assign the failed ledger check to Support desk. That one membership edge puts the previously ready support scope on hold. Every test observation stays the same.

## Tools and assistance

Python, Relate 1.5.0, SQLite, pytest, JUnit XML, Chromium, Playwright, FFmpeg and offline speech synthesis. Codex assisted with research, architecture, source code, sample creation, testing, documentation and demo production. All application code, fixtures and demonstration content were created during the contest. The project runs without an API key.
