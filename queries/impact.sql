WITH RECURSIVE routes(head, reversed_path, depth) AS (
  SELECT id, json_array(test, id), 0 FROM checks WHERE test = :test
  UNION ALL
  SELECT i.parent, json_insert(r.reversed_path, '$[#]', i.parent), r.depth + 1
  FROM includes i JOIN routes r ON i.child = r.head
)
SELECT reversed_path FROM routes WHERE depth > 0
