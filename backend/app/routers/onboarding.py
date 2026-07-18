from fastapi import APIRouter, HTTPException

from app.db.client import get_pool
from app.models.onboarding import OnboardingProfile

router = APIRouter(prefix="/api/onboarding", tags=["onboarding"])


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
        ) VALUES (
            $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13
        )
        RETURNING id
        """,
        profile.native_language,
        profile.purpose,
        profile.purpose_detail,
        profile.interests,
        profile.prior_experience,
        profile.problems_faced,
        profile.looking_for,
        profile.lesson_types,
        profile.time_budget,
        profile.target_timeframe,
        profile.skill_emphasis,
        profile.academic_background,
        profile.self_reported_level,
    )

    profile_id = str(row["id"])
    print(f"\nProfile saved with id={profile_id}\n")

    return {"status": "ok", "profile_id": profile_id}


@router.get("/{profile_id}")
async def get_profile(profile_id: str) -> dict:
    """Retrieve a saved profile by ID."""
    pool = get_pool()

    row = await pool.fetchrow(
        "SELECT * FROM profiles WHERE id = $1",
        profile_id,
    )

    if not row:
        raise HTTPException(status_code=404, detail="Profile not found")

    result = dict(row)
    result["id"] = str(result["id"])
    result["created_at"] = result["created_at"].isoformat()
    return result
