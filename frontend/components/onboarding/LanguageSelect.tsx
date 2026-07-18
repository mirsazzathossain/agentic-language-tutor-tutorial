import { TOTAL_STEPS, type StepProps } from "./types";

const COMMON_LANGUAGES = ["English", "Bangla", "Hindi", "Spanish", "Arabic", "Mandarin", "Portuguese", "Japanese", "Korean", "French"];

export function LanguageSelect({ state, onChange }: StepProps) {
  return (
    <>
      <p className="text-xs font-mono uppercase tracking-wider text-violet-600 font-semibold mb-2">Step 1 of {TOTAL_STEPS} — Your language</p>
      <h1 className="text-3xl font-serif font-semibold mb-2 text-zinc-900">What is your native language?</h1>
      <p className="text-sm text-zinc-500 mb-6 max-w-md">We use this to avoid confusing cognates, pick helpful translations, and anticipate common mistakes speakers of your language tend to make.</p>
      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">Quick pick</p>
      <div className="flex flex-wrap gap-2 mb-4">
        {COMMON_LANGUAGES.map((lang) => (
          <button key={lang} onClick={() => onChange({ nativeLanguage: lang })}
            className={`rounded-full border px-4 py-2 text-sm font-semibold transition-all ${
              state.nativeLanguage === lang ? "border-indigo-600 bg-indigo-600 text-white" : "border-zinc-300 bg-zinc-100 text-zinc-800 hover:border-zinc-400"
            }`}>{lang}</button>
        ))}
      </div>
      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">Or type yours</p>
      <input type="text" value={state.nativeLanguage} onChange={(e) => onChange({ nativeLanguage: e.target.value })}
        placeholder="e.g. Tamil, Urdu, Turkish..."
        className="w-full rounded-xl border border-zinc-300 bg-zinc-50 px-4 py-3 text-sm text-zinc-800 outline-none focus:border-violet-500" />
    </>
  );
}
