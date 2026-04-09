from __future__ import annotations

from fastapi import FastAPI

from .agent import CyberRiskVulnerabilityAgent
from .config import CyberRiskVmConfig
from .engine import CyberRiskVulnerabilityEngine
from .models import (
    CyberRiskVmAgentResponse,
    HealthStatus,
    InventoryAssetInsight,
    InventoryInsightRequest,
    ReadinessStatus,
)

config = CyberRiskVmConfig.from_env()
engine = CyberRiskVulnerabilityEngine(config=config)
agent = CyberRiskVulnerabilityAgent(engine=engine, config=config)

app = FastAPI(
    title=config.service_name,
    version=config.engine_version,
    description="Production-grade cyber risk vulnerability management service for enterprise attack-surface analysis.",
)


@app.get("/health", response_model=HealthStatus)
def health() -> HealthStatus:
    return HealthStatus(status="ok", service=config.service_name, version=config.engine_version)


@app.get("/ready", response_model=ReadinessStatus)
def readiness() -> ReadinessStatus:
    return ReadinessStatus(status="ready", service=config.service_name, engine_version=config.engine_version)


@app.post("/v1/risk/assets:analyze", response_model=list[InventoryAssetInsight])
def analyze_assets(request: InventoryInsightRequest) -> list[InventoryAssetInsight]:
    return engine.analyze(request)


@app.post("/v1/risk/agent:run", response_model=CyberRiskVmAgentResponse)
def run_agent(request: InventoryInsightRequest) -> CyberRiskVmAgentResponse:
    return agent.run(request)


@app.post("/v1/cyber-inventory/insights", response_model=list[InventoryAssetInsight], include_in_schema=False)
def get_inventory_insights(request: InventoryInsightRequest) -> list[InventoryAssetInsight]:
    return analyze_assets(request)


@app.post("/v1/cyber-inventory/agent/run", response_model=CyberRiskVmAgentResponse, include_in_schema=False)
def run_inventory_agent(request: InventoryInsightRequest) -> CyberRiskVmAgentResponse:
    return run_agent(request)
