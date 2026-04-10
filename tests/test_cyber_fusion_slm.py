from fastapi.testclient import TestClient

from cyber_fusion_slm.api import app
from cyber_fusion_slm.model import SmallCyberLanguageModel


def test_model_answers_combined_question_with_combined_intent() -> None:
    model = SmallCyberLanguageModel()

    response = model.answer("How do I use asset exposure and FAIR together for ransomware risk?")

    assert response["intent"] == "combined"
    assert "CRVM and CRQ" in response["answer"]
    assert "fusion-operating-model" in response["citations"]


def test_model_can_answer_crq_question() -> None:
    model = SmallCyberLanguageModel()

    response = model.answer("Quantify ALE for a FAIR scenario")

    assert response["intent"] == "crq"
    assert response["top_source"] == "crq-agent-v2"


def test_api_exposes_ask_and_complete_endpoints() -> None:
    client = TestClient(app)

    ask_response = client.post("/v1/ask", json={"question": "What does CRVM provide to CRQ?"})
    complete_response = client.post("/v1/complete", json={"prompt": "cyber risk", "max_tokens": 8})

    assert ask_response.status_code == 200
    assert ask_response.json()["intent"] == "combined"
    assert complete_response.status_code == 200
    assert complete_response.json()["completion"].startswith("cyber risk")
