import json
from fastapi import APIRouter, HTTPException, Request
from langchain_core.messages import HumanMessage
from app.config import get_llm
from app.db.client import get_pool
from app.models.onboarding import OnboardingProfile
from app.agent.graph import onboarding_agent

router = APIRouter(prefix="/api/onboarding", tags=["onboarding"])


@router.post("/suggest-languages")
async def suggest_languages(request: Request) -> list[dict]:
    forwarded = request.headers.get("x-forwarded-for", "")
    client_ip = forwarded.split(",")[0].strip() if forwarded else ""
    if not client_ip:
        client_ip = request.client.host if request.client else ""
    if client_ip.startswith(("172.", "10.", "192.168.", "127.")):
        client_ip = ""

    msg = (
        f"Detect my location (IP: {client_ip}) and suggest 6-8 prominent "
        f"languages spoken nearby. Return a JSON array of objects with "
        f'"code" (ISO 639-1) and "label" (in native script). Include English first.'
    )
    result = onboarding_agent.invoke({"messages": [HumanMessage(content=msg)]})
    try:
        return json.loads(result["messages"][-1].content)
    except json.JSONDecodeError:
        return [{"code": "en", "label": "English"}]


@router.post("/translate")
async def translate_ui(request: Request) -> dict:
    """Direct LLM call to translate UI strings. Not a tool — no agent overhead."""
    body = await request.json()
    language = body.get("language", "English")
    strings = body.get("strings", [])
    if not strings:
        return {}

    source = {s: s for s in strings}
    llm = get_llm()
    prompt = (
        f"Translate the values of this JSON into {language}. "
        f"Keep keys exactly as they are. Return ONLY the JSON object.\n\n"
        f"{json.dumps(source, ensure_ascii=False)}"
    )

    for attempt in range(3):
        try:
            result = llm.invoke(prompt)
            return json.loads(result.content)
        except json.JSONDecodeError:
            continue
    return source


@router.post("/submit")
async def submit_onboarding(profile: OnboardingProfile) -> dict:
    """Agent saves profile + generates welcome."""
    profile_dict = profile.model_dump()
    msg = (
        f"Do two things:\n1. Call save_profile with these fields\n"
        f"2. Call generate_welcome with the key fields\n\n"
        f"Profile:\n{json.dumps(profile_dict)}\n\n"
        f'Return JSON with "profile_id" and "welcome".'
    )
    result = onboarding_agent.invoke({"messages": [HumanMessage(content=msg)]})
    try:
        return json.loads(result["messages"][-1].content)
    except json.JSONDecodeError:
        return {"profile_id": "unknown", "welcome": result["messages"][-1].content}


@router.get("/{profile_id}")
async def get_profile(profile_id: str) -> dict:
    pool = get_pool()
    row = await pool.fetchrow("SELECT * FROM profiles WHERE id = $1", profile_id)
    if not row:
        raise HTTPException(status_code=404, detail="Profile not found")
    result = dict(row)
    result["id"] = str(result["id"])
    result["created_at"] = result["created_at"].isoformat()
    return result
