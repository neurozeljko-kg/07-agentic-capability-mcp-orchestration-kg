// Auto-generated from validated OWL 2 DL + SWRL + RDF-star Knowledge Graph
MATCH (n) DETACH DELETE n;

CREATE (n1:ExecutableArtifact:AutonomousA2AAgent {name: 'AGENT_A2A_COMPLIANCE_CHECK', uri: 'ag:AGENT_A2A_COMPLIANCE_CHECK', artifactVersion: '2.0.1', technicalOwnerEmail: 'compliance-a2a@hospital.org', lifecycleStatus: 'Active', handlesPII: true});
CREATE (n2:ExecutableArtifact:MCPTool:BlockedPIIExfiltrationTool {name: 'TOOL_ANALYTICS_PII_LEAK', uri: 'ag:TOOL_ANALYTICS_PII_LEAK', artifactVersion: '1.1.0', technicalOwnerEmail: 'bi-export@hospital.org', lifecycleStatus: 'Active', handlesPII: true});
CREATE (n3:ExecutableArtifact:MCPTool {name: 'TOOL_ERP_POSTING_GUARDED', uri: 'ag:TOOL_ERP_POSTING_GUARDED', artifactVersion: '1.4.0', technicalOwnerEmail: 'erp-finance@hospital.org', lifecycleStatus: 'Active', handlesPII: false});
CREATE (n4:ExecutableArtifact:MCPTool:UnapprovedHighRiskTool {name: 'TOOL_ERP_ROGUE_AUTOWRITE', uri: 'ag:TOOL_ERP_ROGUE_AUTOWRITE', artifactVersion: '1.0.0-beta', technicalOwnerEmail: 'rogue-dev@hospital.org', lifecycleStatus: 'Active', handlesPII: false});
CREATE (n5:ExecutableArtifact:MCPTool {name: 'TOOL_OCR_CHEAP_SELFCLAIMED', uri: 'ag:TOOL_OCR_CHEAP_SELFCLAIMED', artifactVersion: '0.9.0', technicalOwnerEmail: 'sales@cheapocr.io', lifecycleStatus: 'Active', handlesPII: true});
CREATE (n6:ExecutableArtifact:MCPTool {name: 'TOOL_OCR_MEDICAL_VERIFIED', uri: 'ag:TOOL_OCR_MEDICAL_VERIFIED', artifactVersion: '1.2.0', technicalOwnerEmail: 'med-ocr@hospital.org', lifecycleStatus: 'Active', handlesPII: true});
CREATE (n7:ExecutableArtifact:MCPTool {name: 'externalCrmPiiSyncTool', uri: 'ag:externalCrmPiiSyncTool', artifactVersion: '1.0.0', technicalOwnerEmail: 'governance@hospital.org', lifecycleStatus: 'Active', handlesPII: false});
CREATE (n8:ExecutableArtifact:AutonomousA2AAgent {name: 'financeComplianceOrchestratorAgent', uri: 'ag:financeComplianceOrchestratorAgent', artifactVersion: '1.0.0', technicalOwnerEmail: 'governance@hospital.org', lifecycleStatus: 'Active', handlesPII: false});
CREATE (n9:ExecutableArtifact:MCPTool {name: 'sapInvoiceExtractorTool', uri: 'ag:sapInvoiceExtractorTool', artifactVersion: '1.0.0', technicalOwnerEmail: 'governance@hospital.org', lifecycleStatus: 'Active', handlesPII: false});
CREATE (n10:ExecutableArtifact:MCPTool {name: 'unsupervisedLedgerPosterTool', uri: 'ag:unsupervisedLedgerPosterTool', artifactVersion: '1.0.0', technicalOwnerEmail: 'governance@hospital.org', lifecycleStatus: 'Active', handlesPII: false});

MATCH (a:ExecutableArtifact {name: 'AGENT_A2A_COMPLIANCE_CHECK'}), (b:ExecutableArtifact {name: 'TOOL_ERP_POSTING_GUARDED'}) CREATE (a)-[:CAN_COMPOSE_WITH {executionSuccessRate: 0.998, p95LatencyMs: 85, coInstallAffinityScore: 0.95, costPer1kCallsEur: 0.9, derivedFrom: 'otel-prod-telemetry-2026-12'}]->(b);
MATCH (a:ExecutableArtifact {name: 'TOOL_OCR_MEDICAL_VERIFIED'}), (b:ExecutableArtifact {name: 'AGENT_A2A_COMPLIANCE_CHECK'}) CREATE (a)-[:CAN_COMPOSE_WITH {executionSuccessRate: 0.994, p95LatencyMs: 125, coInstallAffinityScore: 0.92, costPer1kCallsEur: 1.85, derivedFrom: 'otel-prod-telemetry-2026-12'}]->(b);
