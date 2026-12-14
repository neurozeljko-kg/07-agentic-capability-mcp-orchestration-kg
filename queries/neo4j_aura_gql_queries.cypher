// ==============================================================================
// NEO4J AURADB FREE (n10s + CYPHER / ISO GQL) OPTIMAL CHAIN ROUTING QUERIES
// ==============================================================================

// 1. Initialize neosemantics (n10s) GraphConfig before importing Turtle ontology
CALL n10s.graphconfig.init({
  handleVocabUris: "SHORTEN",
  handleMultival: "ARRAY",
  keepLangTag: false
});

// 2. Optimal Verified Chain Routing using Affinity, Success Rate, and P95 Latency
MATCH path = (start:MCPTool)-[:CAN_COMPOSE_WITH*1..3]->(end:MCPTool)
WHERE start.handlesPII = true
  AND NOT start:UnapprovedHighRiskTool
  AND NOT end:UnapprovedHighRiskTool
WITH path,
     relationships(path) AS rels,
     [n IN nodes(path) | n.uri] AS chainIris
WITH chainIris,
     reduce(totLat = 0, r IN rels | totLat + coalesce(r.p95LatencyMs, 100)) AS totalP95LatencyMs,
     reduce(minSr = 1.0, r IN rels | CASE WHEN coalesce(r.executionSuccessRate, 0.99) < minSr THEN r.executionSuccessRate ELSE minSr END) AS minSuccessRate,
     reduce(avgAff = 1.0, r IN rels | avgAff * coalesce(r.coInstallAffinityScore, 0.90)) AS affinityProduct
RETURN chainIris,
       totalP95LatencyMs,
       minSuccessRate,
       round((minSuccessRate * affinityProduct) / totalP95LatencyMs, 6) AS routingScore
ORDER BY routingScore DESC
LIMIT 5;
