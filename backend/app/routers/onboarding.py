from fastapi import APIRouter

from app.models.onboarding import OnboardingProfile

router = APIRouter(prefix="/api/onboarding", tags=["onboarding"])


@router.post("/submit")
async def submit_onboarding(profile: OnboardingProfile) -> dict:
    """Receive the onboarding profile from the frontend.
    For now, just print it and return a confirmation."""
    print("\n" + "=" * 50)
    print("ONBOARDING PROFILE RECEIVED")
    print("=" * 50)
    print(f"Native language: {profile.native_language}")
    print(f"Purpose:         {profile.purpose}")
    print(f"Interests:       {profile.interests}")
    print(f"Time budget:     {profile.time_budget} min/day")
    print(f"Level:           {profile.self_reported_level}")
    print("=" * 50 + "\n")

    return {"status": "ok", "message": "Profile received"}
