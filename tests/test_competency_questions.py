from rdflib import RDF

from src.mcp_governance_server import (
    AG,
    AgenticGovernanceEngine,
    discover_verified_tool_chain,
    enforce_odrl_guardrail,
    generate_art13_explainability_trace,
)


def test_cq1_verified_three_step_medical_invoice_chain() -> None:
    """CQ1: 3-step chain connecting PDF_Medical_Invoice to ERP_Receipt_JSON under HIPAA + ISO 42001."""
    result = discover_verified_tool_chain(
        intent_text="Process medical invoice into SAP ERP",
        required_regimes=["ag:hipaaRegime", "ag:iso42001Regime"],
        max_latency_ms=500,
    )
    assert result["verified_chain"] == [
        "ag:TOOL_OCR_MEDICAL_VERIFIED",
        "ag:AGENT_A2A_COMPLIANCE_CHECK",
        "ag:TOOL_ERP_POSTING_GUARDED",
    ]
    assert result["within_latency_sla"] is True


def test_cq2_self_claimed_tool_excluded() -> None:
    """CQ2: Identify tools holding only VendorSelfClaim without IndependentThirdPartyAudit."""
    engine = AgenticGovernanceEngine()
    self_claimed = [
        tool
        for tool in engine.graph.subjects(RDF.type, AG.MCPTool)
        if any(
            (att, RDF.type, AG.VendorSelfClaim) in engine.graph
            for att in engine.graph.objects(tool, AG.hasAttestation)
        )
        and not any(
            (att, RDF.type, AG.IndependentThirdPartyAudit) in engine.graph
            for att in engine.graph.objects(tool, AG.hasAttestation)
        )
    ]
    assert self_claimed == [AG.TOOL_OCR_CHEAP_SELFCLAIMED]

    chain_res = discover_verified_tool_chain(
        intent_text="OCR extraction",
        required_regimes=["ag:hipaaRegime"],
    )
    excluded_map = {item["iri"]: item["reasons"] for item in chain_res["excluded_tools"]}
    assert "ag:TOOL_OCR_CHEAP_SELFCLAIMED" in excluded_map
    assert any("VendorSelfClaim" in r for r in excluded_map["ag:TOOL_OCR_CHEAP_SELFCLAIMED"])


def test_cq3_rogue_write_tool_blocked_by_swrl_and_shacl() -> None:
    """CQ3: Write tools lacking HITL duty violate least-privilege policy and are blocked."""
    guard = enforce_odrl_guardrail(
        tool_iri="ag:TOOL_ERP_ROGUE_AUTOWRITE",
        caller_role="ag:ExecutionWriterRole",
        operation_type="ag:StateMutatingWriteOperation",
        payload_contains_pii=False,
        amount_eur=1200.0,
    )
    assert guard["decision"] == "DENY"
    assert guard["odrl_duty_required"] == "ag:HumanInTheLoopApprovalDuty"

    guarded_hitl = enforce_odrl_guardrail(
        tool_iri="ag:TOOL_ERP_POSTING_GUARDED",
        caller_role="ag:ExecutionWriterRole",
        operation_type="ag:StateMutatingWriteOperation",
        payload_contains_pii=False,
        amount_eur=1200.0,
    )
    assert guarded_hitl["decision"] == "REQUIRE_HITL"


def test_cq4_rdf_star_latency_and_min_success_rate() -> None:
    """CQ4: Compute aggregate P95 edge latency and minimum executionSuccessRate from RDF-star telemetry."""
    result = discover_verified_tool_chain(
        intent_text="Process medical invoice",
        required_regimes=["ag:hipaaRegime", "ag:iso42001Regime"],
    )
    assert result["total_edge_p95_latency_ms"] == 210  # 125 ms + 85 ms
    assert result["min_execution_success_rate"] == 0.994


def test_cq5_pii_handling_without_exfiltration_risk() -> None:
    """CQ5: Tools permitted to process handlesPII=true without exfiltration risk."""
    pii_leak_guard = enforce_odrl_guardrail(
        tool_iri="ag:TOOL_ANALYTICS_PII_LEAK",
        caller_role="ag:AuditObserverRole",
        operation_type="ag:ExternalPIIExportOperation",
        payload_contains_pii=True,
    )
    assert pii_leak_guard["decision"] == "DENY"

    verified_ocr_guard = enforce_odrl_guardrail(
        tool_iri="ag:TOOL_OCR_MEDICAL_VERIFIED",
        caller_role="ag:IngestionRole",
        operation_type="ag:ReadOnlyOperation",
        payload_contains_pii=True,
    )
    assert verified_ocr_guard["decision"] == "ALLOW"

    trace = generate_art13_explainability_trace("wf-health-invoice-001")
    assert trace["selected_chain"] == [
        "ag:TOOL_OCR_MEDICAL_VERIFIED",
        "ag:AGENT_A2A_COMPLIANCE_CHECK",
        "ag:TOOL_ERP_POSTING_GUARDED",
    ]
    assert "ag:guardedErpWriteDuty" in trace["odrl_policies_checked"]
