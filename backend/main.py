import os
from typing import List

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(
    title="Collins AI Research Assistant API",
    description="Creates structured research briefs using demo mode or an OpenAI-compatible LLM.",
    version="1.0.0",
)

origins = [item.strip() for item in os.getenv("ALLOWED_ORIGINS", "*").split(",") if item.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or ["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

class ResearchRequest(BaseModel):
    topic: str = Field(min_length=8, max_length=1200)

class ResearchBrief(BaseModel):
    title: str
    overview: str
    key_themes: List[str]
    research_questions: List[str]
    next_steps: List[str]
    search_phrases: List[str]
    mode: str

SYSTEM_PROMPT = """You are a careful academic research planning assistant. Produce a useful research brief, not fabricated facts or citations. Return valid JSON with exactly these keys: title (string), overview (string), key_themes (array of 4-6 concise strings), research_questions (array of 3-5 strings), next_steps (array of 3-5 actionable strings), search_phrases (array of 4-6 search phrases). State uncertainty where relevant. Do not claim to have searched the web or verified sources."""


def demo_brief(topic: str) -> ResearchBrief:
    return ResearchBrief(
        title=topic[:66] + ("…" if len(topic) > 66 else ""),
        overview=(
            f'This brief frames “{topic}” as a research area to investigate. '
            "Begin by defining the scope, identifying the people or systems affected, "
            "and clarifying what evidence would count as a useful answer. This is an "
            "illustrative starting point, not a summary of verified publications."
        ),
        key_themes=[
            "Definitions, scope, and background",
            "Current methods and state of practice",
            "Data quality, access, and measurement",
            "Benefits, limitations, and trade-offs",
            "Ethical, social, and implementation considerations",
        ],
        research_questions=[
            "How is the central problem defined and measured in the literature?",
            "Which approaches are commonly used, and how do they compare?",
            "What evidence supports reported benefits and limitations?",
            "Which gaps remain open for further investigation?",
        ],
        next_steps=[
            "Write a one-sentence research objective and define key terms.",
            "Find recent review papers and foundational studies.",
            "Compare at least three methods using consistent criteria.",
            "Record evidence, limitations, and unanswered questions.",
        ],
        search_phrases=[topic, "systematic literature review", "methods comparison", "research gaps", "case study evidence"],
        mode="demo",
    )


@app.get("/")
def root():
    return {"name": "Collins AI Research Assistant API", "docs": "/docs", "health": "/health"}

@app.get("/health")
def health():
    return {"status": "ok", "llm_configured": bool(os.getenv("OPENAI_API_KEY")), "mode": "llm" if os.getenv("OPENAI_API_KEY") else "demo"}

@app.post("/api/research", response_model=ResearchBrief)
async def create_research_brief(request: ResearchRequest):
    topic = request.topic.strip()
    if len(topic) < 8:
        raise HTTPException(status_code=422, detail="Please enter a research topic of at least 8 characters.")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return demo_brief(topic)

    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    payload = {
        "model": model,
        "temperature": 0.4,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Create a research brief for this topic: {topic}"},
        ],
    }
    try:
        async with httpx.AsyncClient(timeout=45.0) as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json=payload,
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
        import json
        data = json.loads(content)
        brief = ResearchBrief(**data, mode="llm")
        return brief
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"LLM provider returned HTTP {exc.response.status_code}.") from exc
    except (httpx.HTTPError, KeyError, ValueError, TypeError) as exc:
        raise HTTPException(status_code=502, detail="Could not generate a valid research brief from the configured LLM provider.") from exc
