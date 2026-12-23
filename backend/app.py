import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

load_dotenv(Path(__file__).with_name(".env"))
logger = logging.getLogger(__name__)

app = FastAPI(title="Multi-Agent Research System", version="1.0.0")

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://multi-agent-system-tan.vercel.app",
]
origins.extend(
    origin.strip()
    for origin in os.getenv("FRONTEND_ORIGINS", "").split(",")
    if origin.strip()
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


class ResearchRequest(BaseModel):
    topic: str = Field(min_length=1, max_length=2000)


@app.get("/")
def home():
    return {"message": "Multi-Agent Research System Backend is Running"}


@app.get("/health")
def health():
    return {"status": "ok"}


def run_research_pipeline(topic: str) -> dict:
    # Import only when research is requested so health checks work before keys are set.
    from pipeline import run_research_pipeline as run

    return run(topic)


@app.post("/research")
def research(request: ResearchRequest):
    topic = request.topic.strip()
    if not topic:
        raise HTTPException(status_code=400, detail="Topic cannot be empty.")

    try:
        result = run_research_pipeline(topic)
    except Exception as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None) or getattr(exc, "code", None)
        if status == 402:
            logger.error("Research provider requires an API subscription or budget")
            detail = "A research provider requires billing. Check your provider settings."
        elif status in (401, 403):
            logger.error("Research provider rejected authentication")
            detail = "A research provider rejected the API key. Check your backend .env."
        elif status == 429:
            logger.error("Research provider rate limit reached")
            detail = "A research provider quota was reached. Check your Gemini or Tavily limits and try again later."
        else:
            logger.exception("Research pipeline failed")
            detail = "Research pipeline failed. Check the backend terminal for details."
        raise HTTPException(status_code=502, detail=detail) from None

    return {
        "success": True,
        "topic": topic,
        "search_results": result.get("search_results", ""),
        "scraped_content": result.get("scraped_content", ""),
        "report": result.get("report", ""),
        "feedback": result.get("feedback", ""),
    }
