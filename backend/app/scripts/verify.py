"""Selftest: run the full onboarding flow and verify each step.

Usage:
    docker compose exec backend python -m app.scripts.verify
"""

import json
import sys
import httpx

BASE = "http://localhost:8000"
PASSED = 0
FAILED = 0


def check(name: str, ok: bool, detail: str = ""):
    """Record a single check result."""
    global PASSED, FAILED
    status = "✅ PASS" if ok else "❌ FAIL"
    print(f"  {status}  {name}" + (f"  ({detail})" if detail else ""))
    if ok:
        PASSED += 1
    else:
        FAILED += 1


def test_health():
    """Basic check: is the server running?"""
    print("\n── Health check ──")
    r = httpx.get(f"{BASE}/health", timeout=10)
    check("GET /health returns 200", r.status_code == 200)
    check("Response has status=ok", r.json().get("status") == "ok")


def test_suggest_languages() -> list[dict]:
    """Test the language detection agent."""
    print("\n── Suggest languages ──")
    r = httpx.post(f"{BASE}/api/onboarding/suggest-languages", timeout=30)
    check("POST returns 200", r.status_code == 200)

    data = r.json()
    check("Response is a list", isinstance(data, list))
    check("At least 1 language", len(data) >= 1, f"got {len(data)}")

    if data:
        first = data[0]
        check("First item has 'code'", "code" in first)
        check("First item has 'label'", "label" in first)
        check("English is included", any(l.get("code") == "en" for l in data))

    return data


def test_translate():
    """Test the UI translation endpoint."""
    print("\n── Translate UI ──")
    strings = ["Continue", "Travel", "What are you into?"]
    r = httpx.post(
        f"{BASE}/api/onboarding/translate",
        json={"language": "বাংলা", "strings": strings},
        timeout=30,
    )
    check("POST returns 200", r.status_code == 200)

    data = r.json()
    check("Response is a dict", isinstance(data, dict))
    check("All keys present", all(s in data for s in strings), f"keys: {list(data.keys())}")

    # At least one value should be different from the English original
    changed = sum(1 for s in strings if data.get(s, s) != s)
    check("At least one string was translated", changed > 0, f"{changed}/{len(strings)} changed")


def test_submit() -> dict:
    """Test the agent-driven submit (save + welcome)."""
    print("\n── Submit profile ──")
    profile = {
        "native_language": "বাংলা",
        "purpose": "education",
        "purpose_detail": "",
        "interests": ["tech", "books"],
        "prior_experience": "Duolingo",
        "problems_faced": "Got bored",
        "looking_for": "Real conversation",
        "lesson_types": ["conversation"],
        "time_budget": 15,
        "target_timeframe": "3 months",
        "skill_emphasis": ["speaking", "listening"],
        "academic_background": "BSc CS",
        "self_reported_level": "B1",
    }
    r = httpx.post(
        f"{BASE}/api/onboarding/submit",
        json=profile,
        timeout=60,
    )
    check("POST returns 200", r.status_code == 200)

    data = r.json()
    check("Response has profile_id", "profile_id" in data, f"id={data.get('profile_id')}")
    check("Response has welcome", "welcome" in data)
    check("Welcome is non-empty", len(data.get("welcome", "")) > 10)
    check("profile_id is not 'error'", data.get("profile_id") != "error")

    return data


def test_get_profile(profile_id: str):
    """Test retrieving a saved profile from the database."""
    print("\n── Get profile ──")
    r = httpx.get(f"{BASE}/api/onboarding/{profile_id}", timeout=10)
    check("GET returns 200", r.status_code == 200)

    data = r.json()
    check("Profile has correct ID", data.get("id") == profile_id)
    check("Profile has native_language", data.get("native_language") == "বাংলা")
    check("Profile has interests", data.get("interests") == ["tech", "books"])


def main():
    print("=" * 50)
    print("ONBOARDING AGENT SELFTEST")
    print("=" * 50)

    test_health()
    test_suggest_languages()
    test_translate()
    submit_result = test_submit()

    profile_id = submit_result.get("profile_id", "")
    if profile_id and profile_id != "error":
        test_get_profile(profile_id)
    else:
        print("\n── Get profile ──")
        check("Skipped (no valid profile_id)", False)

    print("\n" + "=" * 50)
    print(f"RESULTS: {PASSED} passed, {FAILED} failed")
    print("=" * 50)

    sys.exit(0 if FAILED == 0 else 1)


if __name__ == "__main__":
    main()
