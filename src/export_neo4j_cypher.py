from pathlib import Path
from rdflib import RDF
from src.mcp_governance_server import AG, AgenticGovernanceEngine, _short_name

def export_aura_cypher() -> Path:
    engine = AgenticGovernanceEngine()
    out_path = Path("queries/neo4j_aura_seed.cypher")
    lines: list[str] = [
        "// Auto-generated from validated OWL 2 DL + SWRL + RDF-star Knowledge Graph",
        "MATCH (n) DETACH DELETE n;",
        "",
    ]

    artifacts = sorted(
        set(engine.graph.subjects(RDF.type, AG.MCPTool))
        | set(engine.graph.subjects(RDF.type, AG.AutonomousA2AAgent)),
        key=str,
    )

    for idx, node in enumerate(artifacts, start=1):
        var = f"n{idx}"
        short = _short_name(node)
        local = short.split(":", 1)[1]
        labels = ["ExecutableArtifact"]
        if (node, RDF.type, AG.MCPTool) in engine.graph:
            labels.append("MCPTool")
        if (node, RDF.type, AG.AutonomousA2AAgent) in engine.graph:
            labels.append("AutonomousA2AAgent")
        if (node, RDF.type, AG.UnapprovedHighRiskTool) in engine.graph:
            labels.append("UnapprovedHighRiskTool")
        if (node, RDF.type, AG.BlockedPIIExfiltrationTool) in engine.graph:
            labels.append("BlockedPIIExfiltrationTool")

        ver = str(engine.graph.value(node, AG.artifactVersion) or "1.0.0")
        owner = str(engine.graph.value(node, AG.technicalOwnerEmail) or "governance@hospital.org")
        status = str(engine.graph.value(node, AG.lifecycleStatus) or "Active")
        pii_lit = engine.graph.value(node, AG.handlesPII)
        pii = bool(pii_lit.toPython()) if pii_lit is not None else False

        label_str = ":".join(labels)
        lines.append(
            f"CREATE ({var}:{label_str} {{"
            f"name: '{local}', uri: '{short}', artifactVersion: '{ver}', "
            f"technicalOwnerEmail: '{owner}', lifecycleStatus: '{status}', "
            f"handlesPII: {str(pii).lower()}"
            f"}});"
        )

    lines.append("")
    for src, dst in sorted(engine.graph.subject_objects(AG.canComposeWith), key=str):
        src_name = _short_name(src).split(":", 1)[1]
        dst_name = _short_name(dst).split(":", 1)[1]
        meta = engine.telemetry.get((str(src), str(AG.canComposeWith), str(dst)), {})
        sr = float(meta.get("ag:executionSuccessRate", 0.99))
        lat = int(meta.get("ag:p95LatencyMs", 100))
        aff = float(meta.get("ag:coInstallAffinityScore", 0.90))
        cost = float(meta.get("ag:costPer1kCallsEur", 1.00))
        prov = str(meta.get("prov:wasDerivedFrom", "otel-prod-telemetry-2026-12"))
        lines.append(
            f"MATCH (a:ExecutableArtifact {{name: '{src_name}'}}), (b:ExecutableArtifact {{name: '{dst_name}'}}) "
            f"CREATE (a)-[:CAN_COMPOSE_WITH {{"
            f"executionSuccessRate: {sr}, p95LatencyMs: {lat}, "
            f"coInstallAffinityScore: {aff}, costPer1kCallsEur: {cost}, derivedFrom: '{prov}'"
            f"}}]->(b);"
        )

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path

if __name__ == "__main__":
    p = export_aura_cypher()
    print(f"Generated: {p}")
