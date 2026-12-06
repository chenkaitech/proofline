WITH ranked AS (
  SELECT c.id, c.title, c.test, r.id AS run, b.id AS build, b.sha, e.outcome,
         ROW_NUMBER() OVER (
           PARTITION BY c.id ORDER BY (b.id = :build) DESC, r.id DESC
         ) AS preference
  FROM checks c LEFT JOIN evidence e ON e.test = c.test
  LEFT JOIN runs r ON r.id = e.run
  LEFT JOIN builds b ON b.id = r.build
)
SELECT id, title, test, run, build, sha, outcome,
       CASE WHEN run IS NULL THEN 'MISSING'
            WHEN build <> :build THEN 'STALE'
            WHEN outcome = 'pass' THEN 'VERIFIED'
            WHEN outcome = 'skip' THEN 'SKIPPED'
            ELSE 'FAILED' END AS status
FROM ranked WHERE preference = 1 ORDER BY id
