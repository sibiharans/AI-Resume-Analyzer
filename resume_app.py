
import os, json
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from typing import Optional
from groq import Groq

client = Groq(api_key=os.environ["GROQ_API_KEY"], timeout=30)
MODEL = "openai/gpt-oss-120b"

app = FastAPI()

def analyze_with_llm(resume, job_description):
    prompt = f"""
    Compare the resume with the job description.

    Scoring rules:
    - Matched required skills: 60 points maximum.
    - Relevant experience: 25 points maximum.
    - Education: 15 points maximum.
    - Use only evidence explicitly present in the resume.
    - Apply the same scoring rules consistently.

    Extract all explicitly mentioned skills.
    Do not invent skills or experience.

    Return ONLY valid JSON:
    {{
      "candidate_name": "Name",
      "score": 0,
      "matched_skills": [],
      "missing_skills": [],
      "reasoning": "Explanation"
    }}

    Resume: {resume}
    Job Description: {job_description}
    """

    for _ in range(3):
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        try:
            return json.loads(response.choices[0].message.content)
        except json.JSONDecodeError:
            prompt += "\nReturn valid JSON only."

    raise HTTPException(502, "Invalid JSON after 3 attempts")


@app.post("/analyze")
async def analyze(
    job_description: str = Form(...),
    resume_text: Optional[str] = Form(None),
    resume_file: Optional[UploadFile] = File(None)
):
    if resume_file:
        if not resume_file.filename.lower().endswith((".pdf", ".txt")):
            raise HTTPException(400, "Only PDF and TXT files allowed")

        content = await resume_file.read()
        if not content:
            raise HTTPException(400, "Resume file is empty")

        if resume_file.filename.lower().endswith(".txt"):
            resume = content.decode("utf-8", errors="replace")
        else:
            import pymupdf
            with pymupdf.open(stream=content, filetype="pdf") as doc:
                resume = "\n".join(p.get_text() for p in doc)

    elif resume_text and resume_text.strip():
        resume = resume_text.strip()
    else:
        raise HTTPException(400, "Provide resume text or a file")

    result = analyze_with_llm(resume, job_description)
    return {"success": True, "result": result}
