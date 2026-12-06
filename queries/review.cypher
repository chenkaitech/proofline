MATCH (c:Check)-[:TESTED_BY]->(t:Test)
OPTIONAL MATCH (t)-[e:OBSERVED_IN]->(r:Run)-[:TESTED_BUILD]->(b:Build)
WITH c, t, e, r, b, CASE WHEN b.id = $build THEN 1 ELSE 0 END AS on_target
ORDER BY on_target DESC, r.id DESC
WITH c, t, collect({build: b.id, sha: b.sha, run: r.id, outcome: e.outcome})[0] AS proof
RETURN c.id AS id, c.title AS title, t.id AS test, proof.run AS run,
       proof.build AS build, proof.sha AS sha, proof.outcome AS outcome,
       CASE WHEN proof.run IS NULL THEN 'MISSING'
            WHEN proof.build <> $build THEN 'STALE'
            WHEN proof.outcome = 'pass' THEN 'VERIFIED'
            WHEN proof.outcome = 'skip' THEN 'SKIPPED'
            ELSE 'FAILED' END AS status
ORDER BY id
