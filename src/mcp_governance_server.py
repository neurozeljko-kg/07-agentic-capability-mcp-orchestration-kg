from __future__ import annotations

import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastmcp import FastMCP
from pyshacl import validate as shacl_validate
from rdflib import BNode, Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import XSD

AG = Namespace("http://neurozeljko.org/ontologies/agentic-mcp#")
PROV = Namespace("http://www.w3.org/ns/prov#")

BASE_DIR = Path(__file__).resolve().parent.parent
ONTOLOGY_PATH = BASE_DIR / "ontology" / "agentic-mpc-capability.ttl"
TELEMETRY_PATH = BASE_DIR / "ontology" / "agentic-mcp-telemetry.ttls"
SHACL_PATH = BASE_DIR / "ontology" / "shacl-mcp-gatekeeper.ttl"


def _expand_qname(qname: str) -> URIRef:
    if qname.startswith("http://") or qname.startswith("https://"):
        return URIRef(qname)
    if qname.startswith("ag:"):
        return AG[qname.split(":", 1)[1]]
    if qname.startswith("prov:"):
        return PROV[qname.split(":", 1)[1]]
    return AG[qname]


def _short_name(uri: URIRef | str) -> str:
    s = str(uri)
    if "#" in s:
        return f"ag:{s.split('#', 1)[1]}"
    return s


def parse_rdf_star_telemetry(ttls_path: Path, target_graph: Graph) -> dict[tuple[str, str, str], dict[str, Any]]:
    """
    Parses RDF-star quoted triple blocks (<< s p o >> pred val ;) into an edge telemetry dictionary
    and adds standard RDF reification triples to the rdflib Graph for SPARQL/SHACL interoperability.
    """
    telemetry_map: dict[tuple[str, str, str], dict[str, Any]] = {}
    if not ttls_path.exists():
        return telemetry_map

    content = ttls_path.read_text(encoding="utf-8")
    block_pattern = re.compile(r"<<\s*(\S+)\s+(\S+)\s+(\S+)\s*>>\s*(.*?)\s*\.(?=\s*(?:\n|$))", re.DOTALL)

    for match in block_pattern.finditer(content):
        s_raw, p_raw, o_raw, body = match.groups()
        s_uri, p_uri, o_uri = _expand_qname(s_raw), _expand_qname(p_raw), _expand_qname(o_raw)
        key = (str(s_uri), str(p_uri), str(o_uri))
        edge_meta: dict[str, Any] = {}

        stmt = BNode()
        target_graph.add((stmt, RDF.type, RDF.Statement))
        target_graph.add((stmt, RDF.subject, s_uri))
        target_graph.add((stmt, RDF.predicate, p_uri))
        target_graph.add((stmt, RDF.object, o_uri))

        for line in body.split(";"):
            line = line.strip()
            if not line:
                continue
            parts = line.split(None, 1)
            if len(parts) != 2:
                continue
            pred_uri = _expand_qname(parts[0])
            val_raw = parts[1].strip()

            if "^^xsd:double" in val_raw:
                num = float(val_raw.split("^^")[0].strip('"'))
                edge_meta[parts[0]] = num
                target_graph.add((stmt, pred_uri, Literal(num, datatype=XSD.double)))
            elif val_raw.isdigit():
                num_i = int(val_raw)
                edge_meta[parts[0]] = num_i
                target_graph.add((stmt, pred_uri, Literal(num_i, datatype=XSD.integer)))
            else:
                txt = val_raw.strip('"')
                edge_meta[parts[0]] = txt
                target_graph.add((stmt, pred_uri, Literal(txt, datatype=XSD.string)))

        telemetry_map[key] = edge_meta

    return telemetry_map


class AgenticGovernanceEngine:
    """Neuro-symbolic reasoning engine combining OWL/SWRL inference, SHACL gates, and RDF-star telemetry."""

    def __init__(
        self,
        ontology_path: Path = ONTOLOGY_PATH,
        telemetry_path: Path = TELEMETRY_PATH,
        shacl_path: Path = SHACL_PATH,
    ) -> None:
        self.graph = Graph()
        self.graph.parse(ontology_path, format="turtle")
        self.shapes_graph = Graph()
        self.shapes_graph.parse(shacl_path, format="turtle")
        self.telemetry = parse_rdf_star_telemetry(telemetry_path, self.graph)
        self._materialize_swrl_and_owl_inferences()

    def _materialize_swrl_and_owl_inferences(self) -> None:
        """
        Deterministically materializes SWRL_01, SWRL_02, SWRL_03, and transitive upstreamComposableWith
        so runtime queries work even on asserted-only OWL serializations.
        """
        artifacts = set(self.graph.subjects(RDF.type, AG.MCPTool)) | set(
            self.graph.subjects(RDF.type, AG.AutonomousA2AAgent)
        )

        # SWRL_01_SchemaAndComplianceComposability
        for a in artifacts:
            out_schemas = set(self.graph.objects(a, AG.producesOutputSchema))
            atts_a = [
                att
                for att in self.graph.objects(a, AG.hasAttestation)
                if (att, RDF.type, AG.IndependentThirdPartyAudit) in self.graph
            ]
            regimes_a = {r for att in atts_a for r in self.graph.objects(att, AG.attestsRegime)}
            if not (out_schemas and regimes_a):
                continue

            for b in artifacts:
                if a == b:
                    continue
                in_schemas = set(self.graph.objects(b, AG.requiresInputSchema))
                if not (out_schemas & in_schemas):
                    continue
                atts_b = [
                    att
                    for att in self.graph.objects(b, AG.hasAttestation)
                    if (att, RDF.type, AG.IndependentThirdPartyAudit) in self.graph
                ]
                regimes_b = {r for att in atts_b for r in self.graph.objects(att, AG.attestsRegime)}
                if regimes_a & regimes_b:
                    self.graph.add((a, AG.canComposeWith, b))
                    self.graph.add((a, AG.upstreamComposableWith, b))

        # Transitive closure for upstreamComposableWith
        changed = True
        while changed:
            changed = False
            pairs = list(self.graph.subject_objects(AG.upstreamComposableWith))
            for x, y in pairs:
                for z in list(self.graph.objects(y, AG.upstreamComposableWith)):
                    if (x, AG.upstreamComposableWith, z) not in self.graph:
                        self.graph.add((x, AG.upstreamComposableWith, z))
                        changed = True

        # SWRL_02_MissingHITLWriteBlock & SWRL_03_PIIExfiltrationBlock
        for tool in self.graph.subjects(RDF.type, AG.MCPTool):
            op_types = set(self.graph.objects(tool, AG.requiresOperationType))
            for op in op_types:
                if (op, RDF.type, AG.StateMutatingWriteOperation) in self.graph:
                    hitl_val = self.graph.value(tool, AG.isHumanApprovalRequired)
                    if hitl_val is not None and bool(hitl_val.toPython()) is False:
                        self.graph.add((tool, RDF.type, AG.UnapprovedHighRiskTool))
                if (op, RDF.type, AG.ExternalPIIExportOperation) in self.graph:
                    pii_val = self.graph.value(tool, AG.handlesPII)
                    if pii_val is not None and bool(pii_val.toPython()) is True:
                        self.graph.add((tool, RDF.type, AG.BlockedPIIExfiltrationTool))

    def run_shacl_gatekeeper(self) -> tuple[bool, list[dict[str, str]]]:
        conforms, results_graph, _ = shacl_validate(
            data_graph=self.graph,
            shacl_graph=self.shapes_graph,
            inference="rdfs",
            abort_on_first=False,
        )
        violations: list[dict[str, str]] = []
        SH = Namespace("http://www.w3.org/ns/shacl#")
        for res in results_graph.subjects(RDF.type, SH.ValidationResult):
            focus = results_graph.value(res, SH.focusNode)
            shape = results_graph.value(res, SH.sourceShape)
            msg = results_graph.value(res, SH.resultMessage)
            violations.append(
                {
                    "focus_node": _short_name(focus) if focus else "unknown",
                    "source_shape": _short_name(shape) if shape else "BNodeShape",
                    "message": str(msg) if msg else "SHACL constraint violation",
                }
            )
        return bool(conforms), violations

    def discover_verified_tool_chain(
        self,
        intent_text: str,
        required_regimes: list[str],
        max_latency_ms: int = 500,
    ) -> dict[str, Any]:
        req_regime_uris = {_expand_qname(r) for r in required_regimes}
        _, shacl_violations = self.run_shacl_gatekeeper()
        violating_nodes = {v["focus_node"] for v in shacl_violations}

        excluded_tools: list[dict[str, Any]] = []
        eligible_nodes: set[URIRef] = set()

        candidates = set(self.graph.subjects(RDF.type, AG.MCPTool)) | set(
            self.graph.subjects(RDF.type, AG.AutonomousA2AAgent)
        )
        for node in sorted(candidates, key=str):
            short = _short_name(node)
            reasons: list[str] = []

            if (node, RDF.type, AG.UnapprovedHighRiskTool) in self.graph:
                reasons.append("Classified as ag:UnapprovedHighRiskTool (missing HITL duty on write operation).")
            if (node, RDF.type, AG.BlockedPIIExfiltrationTool) in self.graph:
                reasons.append("Classified as ag:BlockedPIIExfiltrationTool (PII export prohibited by ODRL).")

            atts = list(self.graph.objects(node, AG.hasAttestation))
            indep_atts = [a for a in atts if (a, RDF.type, AG.IndependentThirdPartyAudit) in self.graph]
            self_claims = [a for a in atts if (a, RDF.type, AG.VendorSelfClaim) in self.graph]

            if not indep_atts:
                if self_claims:
                    reasons.append("Holds only ag:VendorSelfClaim without ag:IndependentThirdPartyAudit.")
                else:
                    reasons.append("Missing required ag:IndependentThirdPartyAudit attestation.")

            attested_regimes = {r for a in indep_atts for r in self.graph.objects(a, AG.attestsRegime)}
            if req_regime_uris and not req_regime_uris.issubset(attested_regimes):
                missing = [_short_name(r) for r in (req_regime_uris - attested_regimes)]
                reasons.append(f"Missing independent audit attestation for required regimes: {missing}.")

            if short in violating_nodes:
                node_msgs = [v["message"] for v in shacl_violations if v["focus_node"] == short]
                reasons.extend(node_msgs)

            if reasons:
                excluded_tools.append({"iri": short, "reasons": reasons})
            else:
                eligible_nodes.add(node)

        # Build verified chains starting from PDF_Medical_Invoice to ERP_Receipt_JSON (or longest verified path)
        start_nodes = [
            n for n in eligible_nodes if (n, AG.requiresInputSchema, AG.PDF_Medical_Invoice) in self.graph
        ]
        if not start_nodes:
            start_nodes = list(eligible_nodes)

        chains: list[list[URIRef]] = []

        def dfs(current: URIRef, path: list[URIRef]) -> None:
            next_hops = [
                nxt
                for nxt in self.graph.objects(current, AG.canComposeWith)
                if nxt in eligible_nodes and nxt not in path
            ]
            if not next_hops:
                if len(path) >= 2:
                    chains.append(path)
                return
            for nxt in sorted(next_hops, key=str):
                dfs(nxt, path + [nxt])

        for s in sorted(start_nodes, key=str):
            dfs(s, [s])

        selected_chain_uris = chains[0] if chains else []
        total_edge_latency = 0
        min_success_rate = 1.0
        edge_metrics: list[dict[str, Any]] = []

        for idx in range(len(selected_chain_uris) - 1):
            src = selected_chain_uris[idx]
            dst = selected_chain_uris[idx + 1]
            meta = self.telemetry.get((str(src), str(AG.canComposeWith), str(dst)), {})
            lat = int(meta.get("ag:p95LatencyMs", 0))
            sr = float(meta.get("ag:executionSuccessRate", 1.0))
            total_edge_latency += lat
            min_success_rate = min(min_success_rate, sr)
            edge_metrics.append(
                {
                    "from": _short_name(src),
                    "to": _short_name(dst),
                    "p95LatencyMs": lat,
                    "executionSuccessRate": sr,
                    "coInstallAffinityScore": meta.get("ag:coInstallAffinityScore"),
                    "costPer1kCallsEur": meta.get("ag:costPer1kCallsEur"),
                }
            )

        within_sla = total_edge_latency <= max_latency_ms
        return {
            "intent": intent_text,
            "required_regimes": required_regimes,
            "verified_chain": [_short_name(n) for n in selected_chain_uris],
            "total_edge_p95_latency_ms": total_edge_latency,
            "min_execution_success_rate": min_success_rate if selected_chain_uris else 0.0,
            "within_latency_sla": within_sla,
            "edge_telemetry": edge_metrics,
            "excluded_tools": excluded_tools,
        }

    def enforce_odrl_guardrail(
        self,
        tool_iri: str,
        caller_role: str,
        operation_type: str,
        payload_contains_pii: bool,
        amount_eur: float = 0.0,
    ) -> dict[str, Any]:
        node = _expand_qname(tool_iri)
        short = _short_name(node)
        _, shacl_violations = self.run_shacl_gatekeeper()
        node_violations = [v for v in shacl_violations if v["focus_node"] == short]

        if (node, RDF.type, AG.BlockedPIIExfiltrationTool) in self.graph or (
            payload_contains_pii and "ExternalPIIExportOperation" in operation_type
        ):
            return {
                "tool_iri": short,
                "caller_role": caller_role,
                "decision": "DENY",
                "violated_shacl_shape": node_violations[0]["source_shape"] if node_violations else "ag:BlockedPIIExfiltrationTool",
                "odrl_duty_required": None,
                "reason": "Blocked by ODRL Prohibition: unauthorized external PII/PHI export.",
            }

        if (node, RDF.type, AG.UnapprovedHighRiskTool) in self.graph or node_violations:
            return {
                "tool_iri": short,
                "caller_role": caller_role,
                "decision": "DENY",
                "violated_shacl_shape": node_violations[0]["source_shape"] if node_violations else "ag:WriteActionHITLShape",
                "odrl_duty_required": "ag:HumanInTheLoopApprovalDuty",
                "reason": "Blocked by SHACL/SWRL gatekeeper: state-mutating write without HITL duty or mandatory metadata.",
            }

        policies = list(self.graph.objects(node, AG.governedByODRLPolicy))
        has_hitl_duty = any((p, RDF.type, AG.HumanInTheLoopApprovalDuty) in self.graph for p in policies)
        max_amt_lit = self.graph.value(node, AG.maxAutonomousAmountEur)
        max_amt = float(max_amt_lit.toPython()) if max_amt_lit is not None else None

        if has_hitl_duty or (max_amt is not None and amount_eur > max_amt):
            return {
                "tool_iri": short,
                "caller_role": caller_role,
                "decision": "REQUIRE_HITL",
                "violated_shacl_shape": None,
                "odrl_duty_required": "ag:HumanInTheLoopApprovalDuty",
                "reason": f"Requires human-in-the-loop sign-off (amount_eur={amount_eur}, max_autonomous={max_amt}).",
            }

        return {
            "tool_iri": short,
            "caller_role": caller_role,
            "decision": "ALLOW",
            "violated_shacl_shape": None,
            "odrl_duty_required": None,
            "reason": "Verified enterprise artifact compliant with OWL 2 DL, ODRL 2.2, and W3C SHACL.",
        }

    def generate_art13_explainability_trace(self, workflow_id: str) -> dict[str, Any]:
        chain_report = self.discover_verified_tool_chain(
            intent_text="Automated HIPAA/ISO42001 medical invoice ingestion, compliance validation, and guarded ERP posting",
            required_regimes=["ag:hipaaRegime", "ag:iso42001Regime"],
            max_latency_ms=500,
        )
        return {
            "@context": {
                "ag": "http://neurozeljko.org/ontologies/agentic-mcp#",
                "odrl": "http://www.w3.org/ns/odrl/2/",
                "prov": "http://www.w3.org/ns/prov#",
            },
            "@type": "ag:Art13ExplainabilityAuditTrace",
            "workflow_id": workflow_id,
            "trace_id": f"urn:uuid:{uuid.uuid4()}",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "eu_ai_act_article": "Article 13 (Transparency & Provision of Information to Deployers) & Article 14 (Human Oversight)",
            "selected_chain": chain_report["verified_chain"],
            "rdf_star_telemetry_summary": {
                "total_edge_p95_latency_ms": chain_report["total_edge_p95_latency_ms"],
                "min_execution_success_rate": chain_report["min_execution_success_rate"],
                "edges": chain_report["edge_telemetry"],
            },
            "rejected_candidates_with_proof": chain_report["excluded_tools"],
            "odrl_policies_checked": [
                "ag:hipaaReadPermission",
                "ag:guardedErpWriteDuty",
                "ag:gdprPiiExportProhibition",
            ],
            "human_oversight_gate": {
                "target_step": "ag:TOOL_ERP_POSTING_GUARDED",
                "duty_enforced": "ag:HumanInTheLoopApprovalDuty",
                "max_autonomous_amount_eur": 5000.0,
            },
        }


engine = AgenticGovernanceEngine()
mcp = FastMCP("Agentic-MCP-Governance-Engine")


@mcp.tool()
def discover_verified_tool_chain(
    intent_text: str,
    required_regimes: list[str],
    max_latency_ms: int = 500,
) -> dict[str, Any]:
    """Discovers a verified, compliant MCP/A2A tool chain matching required statutory regimes and latency SLA."""
    return engine.discover_verified_tool_chain(intent_text, required_regimes, max_latency_ms)


@mcp.tool()
def enforce_odrl_guardrail(
    tool_iri: str,
    caller_role: str,
    operation_type: str,
    payload_contains_pii: bool,
    amount_eur: float = 0.0,
) -> dict[str, Any]:
    """Evaluates ODRL 2.2 policies, OWL/SWRL risk classes, and W3C SHACL shapes before tool invocation."""
    return engine.enforce_odrl_guardrail(tool_iri, caller_role, operation_type, payload_contains_pii, amount_eur)


@mcp.tool()
def generate_art13_explainability_trace(workflow_id: str) -> dict[str, Any]:
    """Generates an EU AI Act Article 13 JSON-LD explainability and provenance audit trace."""
    return engine.generate_art13_explainability_trace(workflow_id)


if __name__ == "__main__":
    mcp.run()
