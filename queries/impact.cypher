MATCH p=(s:Scope)-[:INCLUDES*1..]->(c:Check)-[:TESTED_BY]->(t:Test {id: $test})
RETURN [n IN nodes(p) | n.id] AS path
