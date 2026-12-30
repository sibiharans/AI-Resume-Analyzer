
import resume_app
from fastapi.testclient import TestClient

client = TestClient(resume_app.app)

def test_success(monkeypatch):
    def mock_llm(resume, job):
        return {
            "candidate_name": "Arun",
            "score": 85,
            "matched_skills": ["Python", "SQL"],
            "missing_skills": ["AWS"],
            "reasoning": "Good match"
        }

    monkeypatch.setattr(resume_app, "analyze_with_llm", mock_llm)

    response = client.post("/analyze", data={
        "resume_text": "Python and SQL developer",
        "job_description": "Python developer"
    })

    assert response.status_code == 200
    assert response.json()["result"]["score"] == 85


def test_empty_file():
    response = client.post(
        "/analyze",
        data={"job_description": "Python developer"},
        files={"resume_file": ("empty.txt", b"", "text/plain")}
    )
    assert response.status_code == 400


def test_wrong_file_type():
    response = client.post(
        "/analyze",
        data={"job_description": "Python developer"},
        files={"resume_file": ("resume.docx", b"sample", "application/octet-stream")}
    )
    assert response.status_code == 400



    

from unittest.mock import patch

def test_invalid_json_then_success():
    import json

    invalid = type("Response", (), {
        "choices": [type("Choice", (), {
            "message": type("Message", (), {
                "content": "Invalid JSON"
            })()
        })()]
    })()

    valid = type("Response", (), {
        "choices": [type("Choice", (), {
            "message": type("Message", (), {
                "content": json.dumps({
                    "candidate_name": "Arun",
                    "score": 85,
                    "matched_skills": ["Python"],
                    "missing_skills": ["AWS"],
                    "reasoning": "Good match"
                })
            })()
        })()]
    })()

    with patch.object(
        resume_app.client.chat.completions,
        "create",
        side_effect=[invalid, valid]
    ) as mock_llm:

        result = resume_app.analyze_with_llm(
            "Python developer", "Python job"
        )

    assert result["score"] == 85
    assert mock_llm.call_count == 2
