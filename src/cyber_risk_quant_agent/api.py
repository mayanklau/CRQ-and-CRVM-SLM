from fastapi import FastAPI

from .agent import CyberRiskQuantAgent
from .engine import CyberRiskQuantEngine
from .models import CyberRiskAgentResponse, CyberRiskInsight, CyberRiskQuantRequest

app = FastAPI(
    title="Cyber Risk Quantification Agent",
    version="0.1.0",
    description="Production-ready cyber risk quantification and agent service.",
)

engine = CyberRiskQuantEngine()
agent = CyberRiskQuantAgent(engine=engine)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/cyber-risk/insights", response_model=list[CyberRiskInsight])
def get_cyber_risk_insights(request: CyberRiskQuantRequest) -> list[CyberRiskInsight]:
    return engine.analyze(request)


@app.post("/v1/cyber-risk/agent/run", response_model=CyberRiskAgentResponse)
def run_cyber_risk_agent(request: CyberRiskQuantRequest) -> CyberRiskAgentResponse:
    return agent.run(request)
