from fastapi import FastAPI

from .agent import InventoryInsightAgent
from .engine import InventoryInsightEngine
from .models import AgentResponse, InventoryInsight, InventoryInsightRequest

app = FastAPI(
    title="Inventory Insight Agent",
    version="0.1.0",
    description="Production-ready inventory analytics and agent service.",
)

engine = InventoryInsightEngine()
agent = InventoryInsightAgent(engine=engine)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/inventory/insights", response_model=list[InventoryInsight])
def get_inventory_insights(request: InventoryInsightRequest) -> list[InventoryInsight]:
    return engine.analyze(request)


@app.post("/v1/inventory/agent/run", response_model=AgentResponse)
def run_inventory_agent(request: InventoryInsightRequest) -> AgentResponse:
    return agent.run(request)
