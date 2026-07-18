const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export type LanguageSuggestion = { code: string; label: string };

export async function suggestLanguages(): Promise<LanguageSuggestion[]> {
  try {
    const res = await fetch(`${API_BASE}/api/onboarding/suggest-languages`, { method: "POST" });
    if (!res.ok) throw new Error(`Failed: ${res.status}`);
    return res.json();
  } catch (err) {
    console.error("Language suggestion failed:", err);
    return [{ code: "en", label: "English" }, { code: "bn", label: "বাংলা" }, { code: "hi", label: "हिन्दी" }];
  }
}

export async function translateStrings(language: string, strings: string[]): Promise<Record<string, string>> {
  try {
    const res = await fetch(`${API_BASE}/api/onboarding/translate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ language, strings }),
    });
    if (!res.ok) throw new Error(`Failed: ${res.status}`);
    return res.json();
  } catch (err) {
    console.error("Translation failed:", err);
    return {};
  }
}

export async function submitOnboarding(data: Record<string, unknown>): Promise<{ profile_id: string; welcome: string }> {
  const keyMap: Record<string, string> = {
    nativeLanguage: "native_language", purpose: "purpose", purposeDetail: "purpose_detail",
    interests: "interests", priorExperience: "prior_experience", problemsFaced: "problems_faced",
    lookingFor: "looking_for", lessonTypes: "lesson_types", timeBudget: "time_budget",
    targetTimeframe: "target_timeframe", skillEmphasis: "skill_emphasis",
    academicBackground: "academic_background", selfReportedLevel: "self_reported_level",
  };
  const payload: Record<string, unknown> = {};
  for (const [camel, snake] of Object.entries(keyMap)) {
    if (camel in data) payload[snake] = data[camel];
  }
  const res = await fetch(`${API_BASE}/api/onboarding/submit`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(`Submit failed: ${res.status}`);
  return res.json();
}
