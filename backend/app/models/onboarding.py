from pydantic import BaseModel


class OnboardingProfile(BaseModel):
    native_language: str
    purpose: str | None = None
    purpose_detail: str = ""
    interests: list[str] = []
    prior_experience: str = ""
    problems_faced: str = ""
    looking_for: str = ""
    lesson_types: list[str] = []
    time_budget: int | None = None
    target_timeframe: str | None = None
    skill_emphasis: list[str] = []
    academic_background: str = ""
    self_reported_level: str | None = None
