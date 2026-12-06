# Relate by Neo4j Hackathon · Proofline

## Campaign state

Target first place. The distance to first is unknown. The official competition has no live comparative score available to this project. Local work began December 6, 2026 at 20:47 China Standard Time in an empty directory. Time to deadline at intake was approximately 133 hours 13 minutes. The entry is new and uses original, publishable checkout code and first-party test executions.

| Item | Current record |
| --- | --- |
| Candidate version | [Published candidate-1](https://github.com/chenkaitech/proofline/tree/candidate-1), commit `91da4a73094d346f030479fad9a05ac5968c2aa7` |
| Entry | English title, pitch, story, instructions and disclosures in [DEVPOST.md](DEVPOST.md) and [README.md](README.md) |
| Graph | [Single-file Relate store](store/checkout.rl), 36,864 bytes, 16 nodes and 17 relationships before run 103 |
| Recording | [Original review-desk screen recording](demo/proofline.mp4), 99.679 seconds, H.264 video with English narration and open captions |
| Reproduce | `python -m pip install -r requirements.txt`, `python proofline.py review`, `python proofline.py desk`, `python experiments/compare.py` |
| Baseline | SQLite 3.42.0 on Python 3.12.0, window ranking and a recursive CTE. [Queries](queries/) and [measured output](experiments/actual.json) |
| Budget | Local machine, free software, no added paid services |
| Publication | The [public repository](https://github.com/chenkaitech/proofline) and [recording](https://chenkaitech.github.io/proofline/index.html) were published on December 6. GitHub's anonymous API lists both `relate` and `relate-neo4j-hackathon`. Devpost submission still requires separate authorization. |
| Persistence | Keep the authorized repository public with topic `relate` through the end of judging and the actual winner announcement. Recommended additional topic `relate-neo4j-hackathon`. |

## Rules and schedule

The updated formal rules require a new project begun during the contest. The overview also mentions extensions, so this project uses the stricter formal requirement. Public code must include the required topic. Official Section 4 accepts either a video of up to two minutes or a working demo link. The overview asks for a one-to-two-minute video. We selected an original screen recording for both. Only eligible entrants can submit. The entrant supplies their own team and eligibility details when authorizing formal entry. [Official rules, updated Nov 27](https://relate.devpost.com/rules) · [Contest overview](https://relate.devpost.com/)

| Official dimension | Points | Evidence a judge can inspect |
| --- | ---: | --- |
| Relate and connected context | 30 | Open the file, follow the test to its artifact, reverse the question to find the affected scopes |
| Functionality and completeness | 25 | Import a real JUnit case, see one change, reopen the graph, retry the import |
| Usefulness | 20 | The release remains on hold for a specific reproducible ledger defect |
| Documentation and reproducibility | 15 | Pinned runtime, bundled store, explicit CLI and equal-information comparator |
| Creativity | 10 | Show both release branches that inherit the same proof, and exactly which branch clears |

All operational times below are Beijing time. Official deadline is **December 12, 10:00** (December 11, 18:00 PST). The sponsor lists judging December 12–16 and winner announcement December 17 on its calendar. Follow the actual announcement if the dates move.

- December 6–8 · finish the baseline, independent-process checks, clean clone and recording. Use a fresh reviewer if available.
- By December 9, 20:00 · choose the local candidate. Change it only for new evidence or reproducibility failures.
- By December 10, 20:00 · target authorization and anonymous access verification for the public repo, topic and recording.
- By December 11, 20:00 · target authorized submission and capture its receipt, leaving 14 hours for retries.

## Candidate decision

| Candidate | Decision and discriminating query | Current workflow and evaluator change |
| --- | --- | --- |
| Release evidence | A release lead asks which RC2 acceptance checks lack passing evidence for the exact artifact, and which nested scopes inherit a blocker through each route. | Inspect pipeline JUnit artifacts and the requirements tracker. Attach run 103 to the candidate artifact by importing its manifest. Only C1 clears. Customer payments retains its independently failing ledger check. |
| Deployment approvals | A deployment owner asks which protected environments have an eligible independent approver after excluding the person who initiated the deployment. | Inspect GitHub environment rules, listed reviewers and group membership. Remove the sole independent member from a required reviewer team in a small original synthetic roster. Only environments relying on that team lose their last eligible reviewer. |

GitLab already compares test reports across pipelines and can satisfy individual requirements through CI jobs. Its workflows supply a serious alternative. GitHub environments directly implement prevention of self-review. That existing capability and the extra identity and configuration assumptions reduce the case for a standalone approval demo. The second candidate was eliminated at desk research, without a performance comparison. The sponsor-linked idea vault is a reference for possible themes, not a list of entrants or a leaderboard. [GitLab JUnit reports](https://docs.gitlab.com/ci/testing/unit_test_reports/) · [GitLab requirements](https://docs.gitlab.com/user/project/requirements/) · [GitHub environment protections](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) · [Public idea vault](https://github.com/jexp/relate-ideas)

## Experiments and decision

The [pre-run protocol](experiments/protocol.md) records the expected answers. Both engines consumed two original artifact identities, three mapped tests, three captured JUnit cases before the update and one additional case afterward. Report 102 contains both a pass and an intentionally failing test. No customer or proprietary data was used.

| Trial | Measured outcome | Investment decision |
| --- | --- | --- |
| H1 · Release decision | Both engines matched all three expected decisions before and after import and returned identical evidence records, including SHA. Each persistent CLI takes one command to import and refresh. | Keep exact-build provenance. Drop claims of superior correctness or fewer user actions. |
| H2 · Reverse trace | Both engines returned five routes, including two from December launch. Adding Pilot as another parent produced exactly one more path in both engines with the same queries. Relate exposes the path natively. SQL maintains a JSON sequence during recursive traversal. | Go on inspectable scope impact. The direct path query is a demonstrated implementation benefit. Reviewer time savings remain unmeasured. |
| H3 · One membership edge | After run 103, adding the existing C2 to Support desk changed its gate from READY to HOLD. Both engines agreed. The Relate edge count rose by exactly one after two identical requests. All evidence rows were unchanged. | Ship the editable scope check as the judge's unscripted follow-up. |
| Challenge · Wrong evidence | A later skipped RC2 run superseded a pass. A still later RC1 pass left RC2 skipped. A changed artifact hash was rejected. Removing all evidence yielded MISSING. | Preserve these failure cases in the paired experiment. |
| Challenge · Persistence | A new Python process opened the updated store and produced the same evidence. Retrying run 103 produced identical results. | Ship the initial graph and a rebuild command. |
| Commercial relevance | Existing GitLab workflows document the task. The specific workflow has been rehearsed with original test artifacts. No independent release lead has been interviewed or timed. | Prioritize a cold review before expanding scope. Do not claim measured team productivity or ranking. |

To operate the persistent comparator directly:

```sh
python experiments/compare.py --sqlite work/baseline.sqlite
python experiments/compare.py --sqlite work/baseline.sqlite --import-report reports/103.json
```

## Publication and receipt

Clean-clone rehearsal on Windows x64 with an empty Python 3.12.0 environment exposed line-ending normalization in the first JUnit capture. Canonical LF serialization fixed the digest mismatch. A new clone then reopened the bundled store, rebuilt it from the reports, ingested run 103, queried in a new process and matched the measured output. The clean installation used the official PyPI wheel already downloaded and hash-checked locally. The browser walkthrough exercised selection, source report, path query, import and final failure. The recording was checked for codec, duration, visible gate transition and final assertion. Independent user timing remains open.

An HTTPS clone with credential helpers and stored Git configuration disabled returned the exact candidate commit and tree. The bundled graph returned STALE, FAILED and VERIFIED on the three starting checks. The complete paired comparison matched the published reference output. The player is served from the dedicated `gh-pages` branch. The anonymously served MP4 matched all 3,526,771 bytes of the tagged recording by SHA-256. An isolated browser decoded it and advanced past three seconds of playback.

The next external step is Devpost submission, subject to separate entrant authorization. Use the public repository and recording links above, then reopen the entry to check its status and title. Keep any private dashboard receipt with the entrant.

Prior work reused: none. Open-source dependencies and substantial AI assistance are disclosed in the README and Devpost draft. The live demo uses no LLM or paid service.
