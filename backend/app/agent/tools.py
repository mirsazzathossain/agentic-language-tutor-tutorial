import json

import httpx
from langchain_core.tools import tool

from app.config import get_llm


@tool
def detect_location(ip: str = "") -> dict:
    """Detect the user's geographic location based on their IP address.
    Returns country, region, city. If ip is empty, uses server's public IP."""
    url = f"http://ip-api.com/json/{ip}" if ip else "http://ip-api.com/json/"
    try:
        resp = httpx.get(url, timeout=5)
        data = resp.json()
        if data.get("status") == "success":
            return {
                "country": data.get("country", ""),
                "country_code": data.get("countryCode", ""),
                "region": data.get("regionName", ""),
                "city": data.get("city", ""),
            }
    except Exception as e:
        return {"error": str(e)}
    return {"error": "Could not detect location"}


@tool
def save_profile(
    native_language: str, purpose: str = "", purpose_detail: str = "",
    interests: list[str] = [], prior_experience: str = "",
    problems_faced: str = "", looking_for: str = "",
    lesson_types: list[str] = [], time_budget: int = 0,
    target_timeframe: str = "", skill_emphasis: list[str] = [],
    academic_background: str = "", self_reported_level: str = "",
) -> dict:
    """Save the user's onboarding profile to the database. Returns the profile ID."""
    import asyncio
    from app.db.client import get_pool

    async def _save():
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
            native_language, purpose, purpose_detail, interests,
            prior_experience, problems_faced, looking_for, lesson_types,
            time_budget or None, target_timeframe or None, skill_emphasis,
            academic_background, self_reported_level or None,
        )
        return str(row["id"])

    loop = asyncio.get_event_loop()
    profile_id = loop.run_until_complete(_save())
    print(f"\nProfile saved via agent with id={profile_id}\n")
    return {"profile_id": profile_id, "status": "saved"}


@tool
def generate_welcome(
    native_language: str, purpose: str = "", interests: list[str] = [],
    self_reported_level: str = "", time_budget: int = 0,
) -> str:
    """Generate a warm personalized welcome in the user's native language."""
    llm = get_llm()
    prompt = f"""Write a warm, personalized welcome message for a language learner.
Write it entirely in {native_language}.
About them: Purpose: {purpose}, Interests: {', '.join(interests) if interests else 'not specified'},
Level: {self_reported_level or 'not specified'}, Daily time: {time_budget} minutes.
Keep it to 2-3 sentences. Be encouraging. Return ONLY the message."""

    return llm.invoke(prompt).content


@tool
def translate_strings(language: str, strings: list[str]) -> dict:
    """Translate a list of UI strings into the target language.
    Returns a dict mapping each original English string to its translation."""
    if not strings:
        return {}

    source = {s: s for s in strings}
    llm = get_llm()
    prompt = (
        f"Translate the values of this JSON into {language}. "
        f"Keep keys exactly as they are. Return ONLY the JSON object.\n\n"
        f"{json.dumps(source, ensure_ascii=False)}"
    )
    try:
        return json.loads(llm.invoke(prompt).content)
    except json.JSONDecodeError:
        return source


all_tools = [detect_location, save_profile, generate_welcome, translate_strings]
