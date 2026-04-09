from fastapi import FastAPI

from .agent import CyberInventoryInsightAgent
from .engine import CyberInventoryInsightEngine
from .models import CyberInventoryAgentResponse, InventoryAssetInsight, InventoryInsightRequest

app = FastAPI(
    title="Cyber Inventory Insight Agent",
    version="0.1.0",
    description="Production-grade cyber inventory insight service for IT, OT, crypto, and extensible form factors.",
)

engine = CyberInventoryInsightEngine()
agent = CyberInventoryInsightAgent(engine=engine)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/cyber-inventory/insights", response_model=list[InventoryAssetInsight])
def get_inventory_insights(request: InventoryInsightRequest) -> list[InventoryAssetInsight]:
    return engine.analyze(request)


@app.post("/v1/cyber-inventory/agent/run", response_model=CyberInventoryAgentResponse)
def run_inventory_agent(request: InventoryInsightRequest) -> CyberInventoryAgentResponse:
    return agent.run(request)
