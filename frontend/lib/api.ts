const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export type LanguageSuggestion = { code: string; label: string };

// One id per onboarding session, stored so all agent calls for this
// wizard share a thread_id — the backend checkpointer persists the
// conversation across suggest-languages / translate / submit.
function getSessionId(): string {
  if (typeof window === "undefined") return "server";
  const key = "onboarding_session_id";
  let id = localStorage.getItem(key);
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem(key, id);
  }
  return id;
}

async function fetchWithRetry(url: string, options: RequestInit, retries = 3, delayMs = 2000): Promise<Response> {
  for (let i = 0; i < retries; i++) {
    try {
      const res = await fetch(url, options);
      if (res.ok) return res;
      if (res.status >= 500 && i < retries - 1) { await new Promise((r) => setTimeout(r, delayMs)); continue; }
      return res;
    } catch (err) {
      if (i < retries - 1) { await new Promise((r) => setTimeout(r, delayMs)); continue; }
      throw err;
    }
  }
  throw new Error("fetchWithRetry: exhausted retries");
}

export async function suggestLanguages(): Promise<LanguageSuggestion[]> {
  try {
    const res = await fetchWithRetry(`${API_BASE}/api/onboarding/suggest-languages`, {
      method: "POST", headers: { "X-Session-Id": getSessionId() },
    });
    if (!res.ok) throw new Error(`Failed: ${res.status}`);
    return res.json();
  } catch (err) {
    console.error("Language suggestion failed:", err);
    return [{ code: "en", label: "English" }, { code: "bn", label: "বাংলা" }, { code: "hi", label: "हिन्दी" }];
  }
}

export async function translateStrings(language: string, strings: string[]): Promise<Record<string, string>> {
  try {
    const res = await fetchWithRetry(`${API_BASE}/api/onboarding/translate`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Session-Id": getSessionId() },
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
  for (const [camel, snake] of Object.entries(keyMap)) { if (camel in data) payload[snake] = data[camel]; }
  const res = await fetchWithRetry(`${API_BASE}/api/onboarding/submit`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Session-Id": getSessionId() },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(`Submit failed: ${res.status}`);
  return res.json();
}
