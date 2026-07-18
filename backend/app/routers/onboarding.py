import json
from fastapi import APIRouter, HTTPException, Request
from app.db.client import get_pool
from app.models.onboarding import OnboardingProfile
from app.agent.graph import get_agent
from app.harness.runner import run_harness
from app.harness.types import HarnessConfig
from app.harness.guardrails import onboarding_input_guardrail, json_output_guardrail

router = APIRouter(prefix="/api/onboarding", tags=["onboarding"])


def _verify_languages(result: dict) -> tuple[bool, str]:
    try:
        items = json.loads(result["content"])
        if not isinstance(items, list) or len(items) == 0:
            return False, "Expected a non-empty JSON array"
        if not all("code" in i and "label" in i for i in items):
            return False, "Each item needs 'code' and 'label'"
        return True, ""
    except (json.JSONDecodeError, KeyError):
        return False, "Not valid JSON"


def _verify_submit(result: dict) -> tuple[bool, str]:
    try:
        data = json.loads(result["content"])
        if "profile_id" not in data:
            return False, "Missing 'profile_id'"
        if "welcome" not in data:
            return False, "Missing 'welcome'"
    except (json.JSONDecodeError, KeyError):
        return False, "Not valid JSON"

    save_calls = [tc for tc in result.get("tool_calls", []) if tc.get("name") == "save_profile"]
    if not save_calls:
        return False, "Database submission failed: save_profile was never called"

    last_save = str(save_calls[-1].get("content", ""))
    if "profile_id" not in last_save or "error" in last_save.lower():
        return False, "Database submission failed: save_profile did not return a saved profile_id"

    return True, ""


def _verify_translate(result: dict) -> tuple[bool, str]:
    try:
        data = json.loads(result["content"])
        if not isinstance(data, dict) or len(data) == 0:
            return False, "Expected a non-empty JSON object"
        return True, ""
    except (json.JSONDecodeError, KeyError):
        return False, "Not valid JSON"


@router.post("/suggest-languages")
async def suggest_languages(request: Request) -> list[dict]:
    session_id = request.headers.get("x-session-id", "default")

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
    result = run_harness(
        agent=get_agent(), message=msg, thread_id=session_id,
        config=HarnessConfig(
            input_guardrail=onboarding_input_guardrail,
            output_guardrail=json_output_guardrail,
            verify_fn=_verify_languages, max_retries=3,
        ),
    )
    if result.success:
        return json.loads(result.content)
    return [{"code": "en", "label": "English"}]


@router.post("/translate")
async def translate_ui(request: Request) -> dict:
    session_id = request.headers.get("x-session-id", "default")

    body = await request.json()
    language = body.get("language", "English")
    strings = body.get("strings", [])
    if not strings:
        return {}

    msg = (
        f"Call translate_strings with language={language!r} and these strings, "
        f"then return ONLY the resulting JSON object.\n\n"
        f"Strings: {json.dumps(strings, ensure_ascii=False)}"
    )
    result = run_harness(
        agent=get_agent(), message=msg, thread_id=session_id,
        config=HarnessConfig(
            input_guardrail=onboarding_input_guardrail,
            output_guardrail=json_output_guardrail,
            verify_fn=_verify_translate, max_retries=3,
        ),
    )
    if result.success:
        return json.loads(result.content)
    return {s: s for s in strings}


@router.post("/submit")
async def submit_onboarding(profile: OnboardingProfile, request: Request) -> dict:
    session_id = request.headers.get("x-session-id", "default")

    profile_dict = profile.model_dump()
    msg = (
        f"Do two things:\n1. Call save_profile with these fields\n"
        f"2. Call generate_welcome with the key fields\n\n"
        f"Profile:\n{json.dumps(profile_dict)}\n\n"
        f'Return JSON with "profile_id" and "welcome".'
    )
    result = run_harness(
        agent=get_agent(), message=msg, thread_id=session_id,
        config=HarnessConfig(
            input_guardrail=onboarding_input_guardrail,
            output_guardrail=json_output_guardrail,
            verify_fn=_verify_submit, max_retries=3,
        ),
    )
    if result.success:
        return json.loads(result.content)
    return {"profile_id": "error", "welcome": result.error or "Something went wrong."}


@router.get("/debug/state/{session_id}")
async def debug_state(session_id: str) -> dict:
    """Inspect the checkpointed conversation for an onboarding session.
    Dev/tutorial tool — not authenticated, don't ship this as-is."""
    agent = get_agent()
    config = {"configurable": {"thread_id": session_id}}
    snapshot = agent.get_state(config)

    if not snapshot or not snapshot.values:
        return {"session_id": session_id, "found": False, "messages": []}

    messages = snapshot.values.get("messages", [])
    return {
        "session_id": session_id,
        "found": True,
        "checkpoint_id": snapshot.config.get("configurable", {}).get("checkpoint_id"),
        "message_count": len(messages),
        "messages": [
            {
                "type": m.__class__.__name__,
                "content": m.content if isinstance(m.content, str) else str(m.content),
            }
            for m in messages
        ],
    }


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
