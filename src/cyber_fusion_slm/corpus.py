from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class KnowledgeDocument:
    doc_id: str
    title: str
    source: str
    tags: tuple[str, ...]
    body: str


def build_default_corpus() -> list[KnowledgeDocument]:
    return [
        KnowledgeDocument(
            doc_id="crq-overview",
            title="CRQ FAIR Quantification",
            source="crq-agent-v2",
            tags=("crq", "fair", "quantification", "ale", "monte-carlo"),
            body=(
                "CRQ Agent quantifies cyber scenarios with the FAIR model. "
                "It models threat event frequency, vulnerability, loss event frequency, "
                "primary loss, secondary loss, and annualized loss expectancy. "
                "It supports control effectiveness, Monte Carlo simulation, and narrative-to-scenario analysis."
            ),
        ),
        KnowledgeDocument(
            doc_id="crq-api",
            title="CRQ API Surface",
            source="crq-agent-v2",
            tags=("crq", "api", "quantify", "portfolio", "agent"),
            body=(
                "The CRQ API includes /v1/quantify for a single FAIR scenario, "
                "/v1/portfolio for aggregating scenarios, /v1/controls and /v1/threats for catalog access, "
                "and /v1/agent/analyze for turning a narrative into a quantified scenario plus executive summary."
            ),
        ),
        KnowledgeDocument(
            doc_id="crvm-overview",
            title="CRVM Vulnerability Management",
            source="crvm-agent-v2",
            tags=("crvm", "vulnerability", "assets", "exposure", "workflow"),
            body=(
                "CRVM Agent handles cyber risk, vulnerability, exposure, and workflow operations. "
                "It tracks assets, exposures, attack surface conditions, patch posture, configuration posture, "
                "and operational workflows across backend and frontend services."
            ),
        ),
        KnowledgeDocument(
            doc_id="crvm-api",
            title="CRVM Runtime Endpoints",
            source="crvm-agent-v2",
            tags=("crvm", "api", "health", "ready", "operations"),
            body=(
                "The CRVM runtime exposes a service summary on /, liveness on /healthz, and readiness on /readyz. "
                "The wider platform is designed for vulnerability operations, authentication, and workflow-driven remediation."
            ),
        ),
        KnowledgeDocument(
            doc_id="fusion-operating-model",
            title="Combined CRQ and CRVM Operating Model",
            source="combined",
            tags=("combined", "fusion", "workflow", "risk", "vulnerability"),
            body=(
                "CRVM should supply the operational evidence for CRQ. "
                "Asset criticality, internet exposure, patch latency, open findings, privileged access, "
                "and control coverage from CRVM can be mapped into FAIR scenario assumptions in CRQ. "
                "This lets teams move from observed exposure to quantified business loss."
            ),
        ),
        KnowledgeDocument(
            doc_id="fusion-playbook",
            title="Combined Analyst Playbook",
            source="combined",
            tags=("combined", "playbook", "ransomware", "board", "workflow"),
            body=(
                "A combined analyst workflow starts in CRVM by identifying high-risk assets and weak controls. "
                "Those signals are translated into a FAIR scenario in CRQ, quantified with Monte Carlo analysis, "
                "and reported as residual annual loss exposure with remediation priorities."
            ),
        ),
    ]
