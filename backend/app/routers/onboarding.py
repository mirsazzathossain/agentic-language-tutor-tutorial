import json

from fastapi import APIRouter, HTTPException, Request
from langchain_core.messages import HumanMessage

from app.db.client import get_pool
from app.models.onboarding import OnboardingProfile
from app.agent.graph import onboarding_agent

router = APIRouter(prefix="/api/onboarding", tags=["onboarding"])


@router.post("/suggest-languages")
async def suggest_languages(request: Request) -> list[dict]:
    """Use the agent to detect location and suggest languages."""
    # Get client IP (falls back to empty for Docker internal IPs)
    forwarded = request.headers.get("x-forwarded-for", "")
    client_ip = forwarded.split(",")[0].strip() if forwarded else ""
    if not client_ip:
        client_ip = request.client.host if request.client else ""
    if client_ip.startswith(("172.", "10.", "192.168.", "127.")):
        client_ip = ""

    msg = (
        f"Detect my location (IP: {client_ip}) and suggest 6-8 prominent "
        f"languages spoken nearby. Return a JSON array of objects with "
        f'"code" (ISO 639-1) and "label" (in native script). '
        f"Include English first."
    )
    result = onboarding_agent.invoke({"messages": [HumanMessage(content=msg)]})

    last_msg = result["messages"][-1].content
    try:
        return json.loads(last_msg)
    except json.JSONDecodeError:
        return [{"code": "en", "label": "English"}]


@router.post("/submit")
async def submit_onboarding(profile: OnboardingProfile) -> dict:
    """Save the onboarding profile to PostgreSQL."""
    pool = get_pool()

    row = await pool.fetchrow(
        """
        INSERT INTO profiles (
            native_language, purpose, purpose_detail, interests,
            prior_experience, problems_faced, looking_for, lesson_types,
            time_budget, target_timeframe, skill_emphasis,
            academic_background, self_reported_level
        ) VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13)
        RETURNING id
        """,
        profile.native_language, profile.purpose, profile.purpose_detail,
        profile.interests, profile.prior_experience, profile.problems_faced,
        profile.looking_for, profile.lesson_types, profile.time_budget,
        profile.target_timeframe, profile.skill_emphasis,
        profile.academic_background, profile.self_reported_level,
    )

    profile_id = str(row["id"])
    print(f"\nProfile saved with id={profile_id}\n")
    return {"status": "ok", "profile_id": profile_id}


@router.get("/{profile_id}")
async def get_profile(profile_id: str) -> dict:
    """Retrieve a saved profile by ID."""
    pool = get_pool()
    row = await pool.fetchrow("SELECT * FROM profiles WHERE id = $1", profile_id)
    if not row:
        raise HTTPException(status_code=404, detail="Profile not found")
    result = dict(row)
    result["id"] = str(result["id"])
    result["created_at"] = result["created_at"].isoformat()
    return result
