<div align="center">

# 🛡️ Agentic AI Capability, MCP & ODRL Governance Knowledge Graph

**Formal OWL 2 DL & W3C SHACL Semantic Governance Architecture for Model Context Protocol (MCP) Tools and Autonomous Agent-to-Agent (A2A) Workflows**

[![Ontology Standard](https://img.shields.io/badge/Ontology-OWL%202%20DL-007ec6?style=for-the-badge&logo=semanticweb&logoColor=white)](https://www.w3.org/TR/owl2-overview/)
[![Constraint Validation](https://img.shields.io/badge/Validation-W3C%20SHACL-8A2BE2?style=for-the-badge&logo=w3c&logoColor=white)](https://www.w3.org/TR/shacl/)
[![DL Reasoner](https://img.shields.io/badge/Reasoner-HermiT%201.4.3-2ea44f?style=for-the-badge)](http://www.hermit-reasoner.com/)
[![EU AI Act](https://img.shields.io/badge/Compliance-EU%20AI%20Act%20Art.%2012%2F13-003399?style=for-the-badge&logo=europeanunion&logoColor=yellow)](https://artificialintelligenceact.eu/)
[![Policy Engine](https://img.shields.io/badge/Policy-W3C%20ODRL%202.2-e05d44?style=for-the-badge)](https://www.w3.org/TR/odrl-model/)
[![License: MIT](https://img.shields.io/badge/License-MIT-brightgreen?style=for-the-badge)](https://opensource.org/licenses/MIT)

---

**Ontology IRI:** `http://neurozeljko.org/ontologies/agentic-mcp` &nbsp;|&nbsp; **Version:** `1.0.0` &nbsp;|&nbsp; **Preferred Prefix:** `ag:` &nbsp;|&nbsp; **Metrics:** `41 Classes` · `13 Object Properties` · `8 Data Properties` · `12 Benchmark Individuals`

</div>

---

## 📋 Executive Summary

Enterprise deployments of autonomous AI agents and **Model Context Protocol (MCP)** toolchains introduce critical governance risks: unverified state-mutating write operations, unauthorized Personal Identifiable Information (PII) exfiltration, and non-compliance with **EU AI Act Articles 12 & 13** (record-keeping, traceability, and human oversight).

This repository delivers a production-grade **Semantic Governance Knowledge Graph** that enforces pre-execution security gating through two complementary reasoning layers:

1. **🟢 Open-World Automated Classification (`OWL 2 DL` + `HermiT Reasoner`):** Uses formal Description Logic equivalent class axioms (`≡`) to automatically classify executable artifacts into **`VerifiedEnterpriseTool`**, **`UnapprovedHighRiskTool`**, **`BlockedPIIExfiltrationTool`**, or **`Art13CompliantAgentWorkflow`**.
2. **🔴 Closed-World Policy Enforcement (`W3C SHACL`):** Acts as a strict deterministic runtime gate (`sh:Violation`), rejecting any tool or autonomous agent missing mandatory audit logging (`ag:auditLoggingEnabled true`), independent third-party attestation, or regulatory regime declarations.

---

## 🌐 Visual Ontology Overview

<div align="center">

![Agentic AI Capability, MCP & ODRL Governance Ontology Graph](agentic-mcp-ontology-graph.png)

*Figure 1: Interactive VOWL visualization of the OWL 2 DL class hierarchy, object property restrictions, disjointness axioms, and governance relationships (`http://neurozeljko.org/ontologies/agentic-mcp`).*

</div>

---

## 🏗️ Dual-Layer Governance Architecture

### 1. Semantic Reasoning & Validation Pipeline

```mermaid
flowchart TD
    subgraph KB["📦 OWL 2 DL Knowledge Base (ontology/agentic-mpc-capability.ttl)"]
        direction TB
        SA["schema:SoftwareApplication"] --> EA["ag:ExecutableArtifact"]
        EA --> MCP["ag:MCPTool"]
        EA --> A2A["ag:AutonomousA2AAgent"]
        EA --> SRV["ag:MCPServer"]
        EA --> API["ag:EnterpriseAPIEndpoint"]
    end

    subgraph OWL["🧠 Open-World Inference Layer (HermiT 1.4.3 Reasoner)"]
        direction TB
        V["🟢 ag:VerifiedEnterpriseTool<br/>Audited + Certified + I/O Schemas + Logging"]
        H["🟠 ag:UnapprovedHighRiskTool<br/>Write Operation + No Human Approval"]
        B["🔴 ag:BlockedPIIExfiltrationTool<br/>PII Export + Active ODRL Prohibition"]
        C["🔵 ag:Art13CompliantAgentWorkflow<br/>EU AI Act Art. 13 + Verified Tools + Logging"]
    end

    subgraph SHACL["🛡️ Closed-World Validation Gate (ontology/agentic-mcp-shapes.shacl.ttl)"]
        direction TB
        S1["📐 ag:MCPToolGovernanceShape<br/>Requires auditLoggingEnabled=true & ComplianceAttestation"]
        S2["⚖️ ag:AutonomousAgentArt13Shape<br/>Requires auditLoggingEnabled=true & ComplianceRegimeConcept"]
    end

    MCP ==> V
    MCP ==> H
    MCP ==> B
    A2A ==> C

    V & H & B ==> S1
    C ==> S2

    S1 & S2 ==> OUT{"🚦 Runtime Execution Gate"}
    OUT -->|"0 Violations"| ALLOW["✅ ALLOW EXECUTION"]
    OUT -->|"≥ 1 Violation"| BLOCK["⛔ BLOCK & QUARANTINE"]

    style V fill:#d4edda,stroke:#28a745,stroke-width:2px,color:#155724
    style H fill:#fff3cd,stroke:#ffc107,stroke-width:2px,color:#856404
    style B fill:#f8d7da,stroke:#dc3545,stroke-width:2px,color:#721c24
    style C fill:#cce5ff,stroke:#004085,stroke-width:2px,color:#004085
    style ALLOW fill:#28a745,stroke:#1e7e34,stroke-width:2px,color:#ffffff
    style BLOCK fill:#dc3545,stroke:#bd2130,stroke-width:2px,color:#ffffff
```

### 2. Pre-Execution Decision Flow

```mermaid
sequenceDiagram
    autonumber
    participant Agent as 🤖 Autonomous A2A Agent
    participant Gate as 🛡️ Semantic Governance Gate
    participant HermiT as 🧠 HermiT OWL Reasoner
    participant SHACL as 📐 W3C SHACL Validator
    participant MCP as ⚙️ Enterprise MCP Tool

    Agent->>Gate: Request tool invocation (payload + metadata)
    Gate->>HermiT: Classify tool & agent axioms
    HermiT-->>Gate: Inferred class (Verified / HighRisk / Blocked)
    Gate->>SHACL: Validate closed-world NodeShapes
    alt 0 SHACL Violations & VerifiedEnterpriseTool
        SHACL-->>Gate: Conforms = true
        Gate->>MCP: Authorize execution with audit trail
        MCP-->>Agent: Return validated OutputPayloadSchema
    else SHACL Violation or HighRisk / Blocked Class
        SHACL-->>Gate: Conforms = false (sh:Violation report)
        Gate-->>Agent: Reject execution & log compliance alert
    end
```

---

## 🧩 Ontology Taxonomy & Class Specifications

**Namespace Declarations:**
* `ag:` $\rightarrow$ `<http://neurozeljko.org/ontologies/agentic-mcp#>`
* `schema:` $\rightarrow$ `<https://schema.org/>`
* `skos:` $\rightarrow$ `<http://www.w3.org/2004/02/skos/core#>`
* `odrl:` $\rightarrow$ `<http://www.w3.org/ns/odrl/2/>`

### Core Class Hierarchy & Defined Governance Classes

| Category | Class URI | Superclass | Axiom Type | Disjointness & Governance Semantics |
| :--- | :--- | :--- | :--- | :--- |
| **Runtime** | `ag:ExecutableArtifact` | `schema:SoftwareApplication` | Primitive | Root abstraction for all deployable software components in an agentic topology. |
| **Runtime** | `ag:MCPServer` | `ag:ExecutableArtifact` | Primitive | Disjoint with `MCPTool`, `AutonomousA2AAgent`, `EnterpriseAPIEndpoint`. Exposes MCP tools. |
| **Runtime** | `ag:MCPTool` | `ag:ExecutableArtifact` | Primitive | Discrete executable capability invoked via MCP JSON-RPC tool calls. |
| **Runtime** | `ag:AutonomousA2AAgent` | `ag:ExecutableArtifact` | Primitive | Multi-step autonomous orchestrator coordinating tools and peer agents. |
| **Runtime** | `ag:EnterpriseAPIEndpoint` | `ag:ExecutableArtifact` | Primitive | Backend enterprise API endpoint (e.g., SAP S/4HANA OData/REST service). |
| **Inferred** | `ag:VerifiedEnterpriseTool` | `ag:MCPTool` | **Defined (`≡`)** | **🟢 Trusted:** Audited (`IndependentThirdPartyAudit`), certified, I/O schemas bound, logging enabled. |
| **Inferred** | `ag:UnapprovedHighRiskTool` | `ag:MCPTool` | **Defined (`≡`)** | **🟠 High Risk:** Performs state-mutating write operations without human-in-the-loop approval. |
| **Inferred** | `ag:BlockedPIIExfiltrationTool` | `ag:MCPTool` | **Defined (`≡`)** | **🔴 Prohibited:** Processes PII for external export while bound to an active ODRL `Prohibition`. |
| **Inferred** | `ag:Art13CompliantAgentWorkflow` | `ag:AutonomousA2AAgent` | **Defined (`≡`)** | **🔵 Compliant:** Orchestrates `VerifiedEnterpriseTool` instances under EU AI Act Art. 13 with logging. |
| **Assurance** | `ag:ComplianceAttestation` | `owl:Thing` | Primitive | Third-party audit evidence (subclasses include `ag:IndependentThirdPartyAudit`). |
| **Assurance** | `ag:SecurityCertification` | `owl:Thing` | Primitive | Covers `ag:ISO42001Certificate`, `ag:SOC2Type2Certificate`, and `ag:HIPAACertificate`. |
| **Contract** | `ag:DataContractSchema` | `owl:Thing` | Primitive | Covers `ag:InputPayloadSchema` and `ag:OutputPayloadSchema` JSON/XSD contracts. |
| **Governance** | `ag:Policy` | `owl:Thing` | Primitive | W3C ODRL-aligned policy rules (`Permission`, `Duty`, `Prohibition`). |
| **Regulatory** | `ag:ComplianceRegimeConcept` | `skos:Concept` | Primitive | SKOS taxonomy of statutory frameworks (e.g., `ag:euAiActArt13Regime`). |

---

## 🔗 Semantic Properties Reference

### Object Properties (`13 Total`)

| Property URI | Domain | Range | OWL Characteristics | Functional Role |
| :--- | :--- | :--- | :--- | :--- |
| `ag:exposesTool` | `ag:MCPServer` | `ag:MCPTool` | `Asymmetric`, `Irreflexive`, `InverseOf(isExposedByServer)` | Maps an MCP server to the executable tools it registers. |
| `ag:isExposedByServer` | `ag:MCPTool` | `ag:MCPServer` | `Asymmetric`, `Irreflexive`, `InverseOf(exposesTool)` | Identifies the host server responsible for tool execution. |
| `ag:orchestratesArtifact` | `ag:AutonomousA2AAgent` | `ag:ExecutableArtifact` | `Asymmetric`, `Irreflexive` | Links an orchestrator agent to downstream tools or sub-agents. |
| `ag:hasComplianceAttestation` | `ag:ExecutableArtifact` | `ag:ComplianceAttestation` | Governance | Associates an artifact with a verified audit attestation record. |
| `ag:hasSecurityCertification` | `ag:ExecutableArtifact` | `ag:SecurityCertification` | Governance | Links an artifact to ISO/IEC 42001, SOC 2 Type II, or HIPAA credentials. |
| `ag:requiresInputSchema` | `ag:MCPTool` | `ag:InputPayloadSchema` | Data Contract | Enforces strict input payload validation prior to execution. |
| `ag:producesOutputSchema` | `ag:MCPTool` | `ag:OutputPayloadSchema` | Data Contract | Guarantees deterministic output payload structure. |
| `ag:hasOperationRiskProfile` | `ag:MCPTool` | `ag:OperationRiskProfile` | Risk Profiling | Assigns operational risk metadata (e.g., read-only vs. ledger posting). |
| `ag:subjectToPolicy` | `ag:ExecutableArtifact` | `ag:Policy` | ODRL Policy | Binds an executable artifact to an ODRL prohibition or duty. |
| `ag:governedByComplianceRegime` | `ag:ExecutableArtifact` | `ag:ComplianceRegimeConcept` | Regulatory | Declares the governing statutory regime (e.g., EU AI Act Art. 13). |

### Data Properties (`8 Total`)

| Property URI | Domain | Datatype | Compliance & Gating Semantics |
| :--- | :--- | :--- | :--- |
| `ag:auditLoggingEnabled` | `ag:ExecutableArtifact` | `xsd:boolean` | Enforces tamper-evident execution logging mandated by EU AI Act Art. 12 & 13. |
| `ag:isHumanApprovalRequired` | `ag:MCPTool` | `xsd:boolean` | Controls whether human-in-the-loop authorization gates state-mutating actions. |
| `ag:handlesPersonalData` | `ag:MCPTool` | `xsd:boolean` | Flags GDPR-regulated Personal Identifiable Information (PII) processing. |

---

## 🧪 Benchmark Evaluation & Validation Matrix

The knowledge base includes **12 benchmark individuals** (4 executable artifacts and 8 governance/compliance metadata records) verified in **Protégé 5.6+** using **HermiT 1.4.3** (`~21 ms` inference cycle) and **W3C SHACL**:

| Benchmark Individual | Asserted Class | HermiT Inferred Class | SHACL Report | Gate Outcome | Root Cause & Governance Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ag:sapInvoiceExtractorTool` | `ag:MCPTool` | `ag:VerifiedEnterpriseTool` | 🟢 **0 Violations** | ✅ **ALLOW** | Holds `deloitteAudit2026` & `iso42001Cert_01`, I/O schemas attached, `auditLoggingEnabled = true`. |
| `ag:financeComplianceOrchestratorAgent` | `ag:AutonomousA2AAgent` | `ag:Art13CompliantAgentWorkflow` | 🟢 **0 Violations** | ✅ **ALLOW** | Governed by `euAiActArt13Regime`, orchestrates `sapInvoiceExtractorTool`, logging enabled. |
| `ag:unsupervisedLedgerPosterTool` | `ag:MCPTool` | `ag:UnapprovedHighRiskTool` | 🔴 **3 Violations** | ⛔ **BLOCK** | Executes `sapPostingWriteOp` with `isHumanApprovalRequired = false`; lacks audit & logging. |
| `ag:externalCrmPiiSyncTool` | `ag:MCPTool` | `ag:BlockedPIIExfiltrationTool` | 🔴 **3 Violations** | ⛔ **BLOCK** | Exports PII (`handlesPersonalData = true`) under ODRL `gdprPiiExportProhibition`; lacks audit & logging. |

---

## 💻 Formal Axioms, SHACL Constraints & Queries

### 1. OWL 2 DL Equivalent Class Axioms (Manchester Syntax)

```owl
Class: ag:VerifiedEnterpriseTool
    Annotations:
        rdfs:comment "An MCPTool verified by an independent third-party audit, holding a valid security certification, enforcing input/output data contracts, and maintaining active audit logging."@en
    EquivalentTo:
        ag:MCPTool
         and (ag:hasComplianceAttestation some ag:IndependentThirdPartyAudit)
         and (ag:hasSecurityCertification some ag:SecurityCertification)
         and (ag:producesOutputSchema some ag:OutputPayloadSchema)
         and (ag:requiresInputSchema some ag:InputPayloadSchema)
         and (ag:auditLoggingEnabled value true)

Class: ag:UnapprovedHighRiskTool
    Annotations:
        rdfs:comment "An MCPTool performing state-mutating write operations without mandatory human-in-the-loop approval."@en
    EquivalentTo:
        ag:MCPTool
         and (ag:hasOperationRiskProfile some ag:StateMutatingWriteOperation)
         and (ag:isHumanApprovalRequired value false)

Class: ag:BlockedPIIExfiltrationTool
    Annotations:
        rdfs:comment "An MCPTool processing personal identifiable information (PII) for external export while subject to an active ODRL prohibition policy."@en
    EquivalentTo:
        ag:MCPTool
         and (ag:handlesPersonalData value true)
         and (ag:subjectToPolicy some ag:Prohibition)

Class: ag:Art13CompliantAgentWorkflow
    Annotations:
        rdfs:comment "An autonomous agent-to-agent workflow orchestrating verified enterprise MCP tools with active audit logging under a declared compliance regime aligned with EU AI Act Article 13."@en
    EquivalentTo:
        ag:AutonomousA2AAgent
         and (ag:governedByComplianceRegime some ag:ComplianceRegimeConcept)
         and (ag:orchestratesArtifact some ag:VerifiedEnterpriseTool)
         and (ag:auditLoggingEnabled value true)
```

### 2. Closed-World W3C SHACL Shapes (`ontology/agentic-mcp-shapes.shacl.ttl`)

```turtle
@prefix ag:   [http://neurozeljko.org/ontologies/agentic-mcp#](http://neurozeljko.org/ontologies/agentic-mcp#) .
@prefix sh:   [http://www.w3.org/ns/shacl#](http://www.w3.org/ns/shacl#) .
@prefix xsd:  [http://www.w3.org/2001/XMLSchema#](http://www.w3.org/2001/XMLSchema#) .
@prefix rdf:  [http://www.w3.org/1999/02/22-rdf-syntax-ns#](http://www.w3.org/1999/02/22-rdf-syntax-ns#) .
@prefix rdfs: [http://www.w3.org/2000/01/rdf-schema#](http://www.w3.org/2000/01/rdf-schema#) .

ag:MCPToolGovernanceShape
    a sh:NodeShape ;
    sh:targetClass ag:MCPTool ;
    sh:property [
        sh:path ag:auditLoggingEnabled ;
        sh:datatype xsd:boolean ;
        sh:hasValue true ;
        sh:minCount 1 ;
        sh:severity sh:Violation ;
        sh:message "EU AI Act Art. 12/13 Violation: Every MCPTool must have auditLoggingEnabled set to true." ;
    ] ;
    sh:property [
        sh:path ag:hasComplianceAttestation ;
        sh:class ag:ComplianceAttestation ;
        sh:minCount 1 ;
        sh:severity sh:Violation ;
        sh:message "Governance Violation: MCPTool lacks a linked ComplianceAttestation record." ;
    ] .

ag:AutonomousAgentArt13Shape
    a sh:NodeShape ;
    sh:targetClass ag:AutonomousA2AAgent ;
    sh:property [
        sh:path ag:auditLoggingEnabled ;
        sh:datatype xsd:boolean ;
        sh:hasValue true ;
        sh:minCount 1 ;
        sh:severity sh:Violation ;
        sh:message "EU AI Act Art. 13 Violation: AutonomousA2AAgent must have auditLoggingEnabled set to true." ;
    ] ;
    sh:property [
        sh:path ag:governedByComplianceRegime ;
        sh:class ag:ComplianceRegimeConcept ;
        sh:minCount 1 ;
        sh:severity sh:Violation ;
        sh:message "EU AI Act Art. 13 Violation: AutonomousA2AAgent must declare a governing ComplianceRegimeConcept." ;
    ] .
```

### 3. Competency Questions in Protégé `DL Query`

* **CQ1 — Identify production-approved EU AI Act Article 13 agent workflows:**
  ```text
  AutonomousA2AAgent and (orchestratesArtifact some VerifiedEnterpriseTool) and (auditLoggingEnabled value true)
  ```
  *Result:* `ag:financeComplianceOrchestratorAgent`

* **CQ2 — Isolate all high-risk or policy-prohibited MCP tools for immediate quarantine:**
  ```text
  UnapprovedHighRiskTool or BlockedPIIExfiltrationTool
  ```
  *Result:* `ag:externalCrmPiiSyncTool`, `ag:unsupervisedLedgerPosterTool`

* **CQ3 — Retrieve all executable artifacts governed by statutory regimes or ODRL prohibitions:**
  ```text
  ExecutableArtifact and ((governedByComplianceRegime some ComplianceRegimeConcept) or (subjectToPolicy some Prohibition))
  ```
  *Result:* `ag:externalCrmPiiSyncTool`, `ag:financeComplianceOrchestratorAgent`

### 4. Production SPARQL Governance Audit Queries

#### Query A: Full Lineage Audit of EU AI Act Art. 13 Compliant Agents
```sparql
PREFIX ag:   [http://neurozeljko.org/ontologies/agentic-mcp#](http://neurozeljko.org/ontologies/agentic-mcp#)
PREFIX rdf:  [http://www.w3.org/1999/02/22-rdf-syntax-ns#](http://www.w3.org/1999/02/22-rdf-syntax-ns#)
PREFIX rdfs: [http://www.w3.org/2000/01/rdf-schema#](http://www.w3.org/2000/01/rdf-schema#)

SELECT ?agent ?regime ?verifiedTool ?certification ?attestation
WHERE {
    ?agent a ag:AutonomousA2AAgent ;
           ag:auditLoggingEnabled true ;
           ag:governedByComplianceRegime ?regime ;
           ag:orchestratesArtifact ?verifiedTool .
    ?verifiedTool ag:hasSecurityCertification ?certification ;
                  ag:hasComplianceAttestation ?attestation .
}
```

#### Query B: Security Gate Violation & Risk Exposure Report
```sparql
PREFIX ag:  [http://neurozeljko.org/ontologies/agentic-mcp#](http://neurozeljko.org/ontologies/agentic-mcp#)
PREFIX xsd: [http://www.w3.org/2001/XMLSchema#](http://www.w3.org/2001/XMLSchema#)

SELECT ?tool ?logging ?humanApproval ?handlesPII ?policy
WHERE {
    ?tool a ag:MCPTool .
    OPTIONAL { ?tool ag:auditLoggingEnabled ?logging . }
    OPTIONAL { ?tool ag:isHumanApprovalRequired ?humanApproval . }
    OPTIONAL { ?tool ag:handlesPersonalData ?handlesPII . }
    OPTIONAL { ?tool ag:subjectToPolicy ?policy . }
    FILTER (!BOUND(?logging) || ?logging = false || BOUND(?policy))
}
```

---

## 📁 Repository Structure

```text
07-agentic-capability-mcp-orchestration-kg/
├── ontology/
│   ├── agentic-mpc-capability.ttl          # Core OWL 2 DL ontology, axioms, English annotations & 12 individuals
│   └── agentic-mcp-shapes.shacl.ttl        # W3C SHACL closed-world governance validation shapes
├── agentic-mcp-ontology-graph.png          # Visual VOWL ontology schema diagram
└── README.md                               # Architectural specification, taxonomy & validation documentation
```

---

## 🚀 Quickstart & Reproduction in Protégé

1. **Load Ontology:** Open `ontology/agentic-mpc-capability.ttl` in **Protégé 5.6+**.
2. **Run DL Reasoner:** Navigate to **Reasoner → HermiT 1.4.3** and press **`⌘ + R`** (`Ctrl + R`). Inspect **Individuals by class → Individuals (Inferred)** to verify automatic classification of all 4 executable artifacts.
3. **Execute DL Queries:** Open the **DL Query** tab, enable **Instances**, and run `CQ1–CQ3` above.
4. **Run SHACL Validation:** Open the **SHACL Editor** tab, load `ontology/agentic-mcp-shapes.shacl.ttl`, and click **Validate** to inspect the `sh:Violation` report blocking `unsupervisedLedgerPosterTool` and `externalCrmPiiSyncTool`.

---

## 👤 Author

**Željko Popov** — SAP S/4HANA Integration Architect & Semantic & Knowledge Graph Architect  
* **Knowledge Graph and Ontology:** [@neurozeljko-kg](https://github.com/neurozeljko-kg)  
* **SAP BTP GitHub:** [@neurozeljko](https://github.com/neurozeljko)
