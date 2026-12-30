# AI Resume Analyzer

## 1. Purpose
AI Resume Analyzer compares a candidate's resume with a job description. It extracts skills, identifies matched and missing skills, and generates a suitability score with reasoning.

## 2. Architecture
- FastAPI: REST API
- Groq LLM: Resume analysis
- PyMuPDF: PDF text extraction
- Pytest: API testing

### Workflow
1. User uploads a PDF/TXT resume or enters resume text.
2. API extracts resume text.
3. Groq LLM compares it with the job description.
4. API returns structured JSON with score, skills and reasoning.

## 3. Setup

Install dependencies:

```bash
pip install fastapi uvicorn python-multipart pymupdf groq pytest httpx tiktoken
```

## 4. Environment Configuration

Set your Groq API key as an environment variable:

```powershell
$env:GROQ_API_KEY="your_groq_api_key"
```

Use `.env.example` as a template. Never upload your actual API key.

## 5. Run the Application

```bash
uvicorn resume_app:app --reload
```

Open API documentation:

http://127.0.0.1:8000/docs

## 6. Example API Request

```bash
curl -X POST "http://127.0.0.1:8000/analyze" -F "job_description=Python developer with SQL skills" -F "resume_text=John has 3 years of Python and SQL experience."
```

## 7. Example Response

```json
{
  "success": true,
  "result": {
    "candidate_name": "John",
    "score": 85,
    "matched_skills": ["Python", "SQL"],
    "missing_skills": [],
    "reasoning": "The candidate has relevant Python and SQL experience."
  }
}
```

Actual results depend on the resume and job description.

## 8. Testing

```bash
pytest -q test_resume.py
```

Tests cover successful responses, invalid JSON retry, empty files and unsupported file types.

## 9. Limitations
- AI-generated results may contain errors.
- Poor resume quality can affect extraction.
- Scores are estimates, not guaranteed hiring decisions.
- Human review is required before recruitment decisions.

## 10. Fairness Note
The system should evaluate candidates using job-related skills and experience. It should not make decisions based on gender, age, religion, ethnicity or other protected characteristics. Human review is necessary to identify and reduce potential bias.
