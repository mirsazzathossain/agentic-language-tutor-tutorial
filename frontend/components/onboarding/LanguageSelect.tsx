import { useEffect, useState } from "react";
import { suggestLanguages, type LanguageSuggestion } from "@/lib/api";
import { TOTAL_STEPS, type StepProps } from "./types";

export function LanguageSelect({ state, onChange }: StepProps) {
  const [languages, setLanguages] = useState<LanguageSuggestion[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    suggestLanguages()
      .then(setLanguages)
      .finally(() => setLoading(false));
  }, []);

  return (
    <>
      <p className="text-xs font-mono uppercase tracking-wider text-violet-600 font-semibold mb-2">
        Step 1 of {TOTAL_STEPS} — Your language
      </p>
      <h1 className="text-3xl font-serif font-semibold mb-2 text-zinc-900">
        What is your native language?
      </h1>
      <p className="text-sm text-zinc-500 mb-6 max-w-md">
        We detected your location and suggest languages spoken nearby.
      </p>

      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">
        Suggested for your region
      </p>

      {loading ? (
        <div className="flex items-center gap-2 mb-4 text-sm text-zinc-400">
          <span className="inline-block w-4 h-4 border-2 border-violet-400 border-t-transparent rounded-full animate-spin" />
          Detecting your location...
        </div>
      ) : (
        <div className="flex flex-wrap gap-2 mb-4">
          {languages.map((lang) => (
            <button key={lang.code} onClick={() => onChange({ nativeLanguage: lang.label })}
              className={`rounded-full border px-4 py-2 text-sm font-semibold transition-all ${
                state.nativeLanguage === lang.label
                  ? "border-indigo-600 bg-indigo-600 text-white"
                  : "border-zinc-300 bg-zinc-100 text-zinc-800 hover:border-zinc-400"
              }`}>{lang.label}</button>
          ))}
        </div>
      )}

      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">Or type yours</p>
      <input type="text" value={state.nativeLanguage}
        onChange={(e) => onChange({ nativeLanguage: e.target.value })}
        placeholder="e.g. Tamil, Urdu, Turkish..."
        className="w-full rounded-xl border border-zinc-300 bg-zinc-50 px-4 py-3 text-sm text-zinc-800 outline-none focus:border-violet-500" />
    </>
  );
}
