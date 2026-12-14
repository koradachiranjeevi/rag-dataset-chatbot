from unittest.mock import patch

from fastapi.testclient import TestClient

from server import app
from src import config


def _mock_generate(self, question, hits):
    return "Sunrise Institute of Technology offers **B.Tech, M.Tech, MBA**, and **MCA** programs."


def test_api_health():
    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "ok"
        assert data["records"] >= 40
        assert data["model"] == config.GROQ_MODEL


def test_api_chat_grounded_answer():
    with patch("src.llm.GroqLLM.generate", new=_mock_generate):
        with TestClient(app) as client:
            res = client.post("/api/chat", json={"question": "What courses are available?"})
            assert res.status_code == 200
            data = res.json()
            assert data["grounded"] is True
            assert "B.Tech" in data["answer"]
            assert len(data["sources"]) >= 1
            assert "score" in data["sources"][0]
            assert isinstance(data["latency_ms"], int)


def test_api_chat_out_of_dataset_fallback():
    with TestClient(app) as client:
        res = client.post("/api/chat", json={"question": "What is the weather today?"})
        assert res.status_code == 200
        data = res.json()
        assert data["grounded"] is False
        assert data["answer"] == config.FALLBACK_MESSAGE
        assert data["sources"] == []


def test_api_chat_empty_input_rejected():
    with TestClient(app) as client:
        res = client.post("/api/chat", json={"question": "   "})
        assert res.status_code in (400, 422)
