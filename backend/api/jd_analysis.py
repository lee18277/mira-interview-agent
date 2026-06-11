"""JD analysis API endpoint."""

from __future__ import annotations

import json
import uuid

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import delete, select

from agent.llm.factory import LLMFactory
from agent.profile_loader import ProfileLoader
from config.settings import settings
from service.llm_json import parse_llm_json
from storage.db.engine import async_session_factory
from storage.db.models import JobDescription

router = APIRouter(tags=["jd-analysis"])


class JdAnalyzeRequest(BaseModel):
    """Request body for JD analysis."""

    text: str = Field(..., min_length=1, description="Job description text")
    user_id: str = "default"
    title: str | None = None


def _jd_to_response(row: JobDescription) -> dict:
    analysis_result = None
    if row.analysis_result:
        try:
            analysis_result = json.loads(row.analysis_result)
        except json.JSONDecodeError:
            analysis_result = None

    return {
        "id": row.id,
        "user_id": row.user_id,
        "title": row.title,
        "content": row.content,
        "analysis_result": analysis_result,
        "created_at": row.created_at.isoformat() if row.created_at else None,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


def _infer_title(text: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped[:80]
    return "Untitled JD"


@router.post("/jd/analyze")
async def analyze_jd(body: JdAnalyzeRequest):
    """Analyze a job description and return structured insights."""
    profile_loader = ProfileLoader("config/agents")
    profile_loader.load_all()
    profile = profile_loader.get("jd-analyzer")

    if not profile:
        raise HTTPException(500, "jd-analyzer profile not found")

    # Load prompt template
    with open(profile.prompt_template, encoding="utf-8") as f:
        prompt = f.read()

    # Create LLM
    llm = LLMFactory.create(
        profile.llm.provider,
        {
            "api_key": settings.get_api_key(profile.llm.provider),
            "model": profile.llm.model,
            "temperature": profile.llm.temperature,
        },
    )

    # Call LLM
    messages = [
        {"role": "system", "content": prompt},
        {"role": "user", "content": body.text},
    ]

    result = await llm.chat(messages)

    if result.error:
        raise HTTPException(502, f"LLM error: {result.error}")

    if not result.text:
        raise HTTPException(502, "LLM returned empty response")

    # Parse JSON
    try:
        data = parse_llm_json(result.text)
    except json.JSONDecodeError:
        raise HTTPException(500, f"LLM returned invalid JSON: {result.text[:200]}")

    jd_id = str(uuid.uuid4())
    row = JobDescription(
        id=jd_id,
        user_id=body.user_id,
        title=body.title or _infer_title(body.text),
        content=body.text,
        analysis_result=json.dumps(data, ensure_ascii=False),
    )
    async with async_session_factory() as db:
        db.add(row)
        await db.commit()
        await db.refresh(row)

    return {
        "id": row.id,
        "user_id": row.user_id,
        "title": row.title,
        "content": row.content,
        "created_at": row.created_at.isoformat() if row.created_at else None,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
        **data,
    }


@router.get("/jd")
async def list_jds(user_id: str = "default"):
    """List saved job descriptions for a user."""
    async with async_session_factory() as db:
        result = await db.execute(
            select(JobDescription)
            .where(JobDescription.user_id == user_id)
            .order_by(JobDescription.updated_at.desc())
        )
        rows = result.scalars().all()
    return [_jd_to_response(row) for row in rows]


@router.get("/jd/{jd_id}")
async def get_jd(jd_id: str):
    """Get one saved job description."""
    async with async_session_factory() as db:
        result = await db.execute(
            select(JobDescription).where(JobDescription.id == jd_id)
        )
        row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="JD not found")
    return _jd_to_response(row)


@router.delete("/jd/{jd_id}")
async def delete_jd(jd_id: str):
    """Delete one saved job description."""
    async with async_session_factory() as db:
        result = await db.execute(
            delete(JobDescription).where(JobDescription.id == jd_id)
        )
        await db.commit()
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="JD not found")
    return {"status": "ok", "id": jd_id}
