import { TOTAL_STEPS, type StepProps } from "./types";

const LEVELS = [
  { value: "A1", label: "A1 — Beginner" }, { value: "A2", label: "A2 — Elementary" },
  { value: "B1", label: "B1 — Intermediate" }, { value: "B2", label: "B2 — Upper Intermediate" },
  { value: "C1", label: "C1 — Advanced" }, { value: "C2", label: "C2 — Proficient" },
  { value: "unsure", label: "Not sure" },
];

export function LevelSelect({ state, onChange, t }: StepProps) {
  return (
    <>
      <p className="text-xs font-mono uppercase tracking-wider text-violet-600 font-semibold mb-2">Step 6 of {TOTAL_STEPS}</p>
      <h1 className="text-3xl font-serif font-semibold mb-2 text-zinc-900">{t("How would you rate yourself?")}</h1>
      <p className="text-sm text-zinc-500 mb-6 max-w-md">{t("Pick the closest level. If you are not sure, that is perfectly fine.")}</p>
      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">{t("CEFR level")}</p>
      <div className="flex flex-col gap-2">
        {LEVELS.map((lvl) => (
          <button key={lvl.value} onClick={() => onChange({ selfReportedLevel: lvl.value })}
            className={`text-left rounded-xl border px-4 py-3 text-sm font-semibold transition-all ${
              state.selfReportedLevel === lvl.value ? "border-indigo-600 bg-indigo-50 text-indigo-700" : "border-zinc-300 bg-zinc-50 text-zinc-700 hover:border-zinc-400"
            }`}>{t(lvl.label)}</button>
        ))}
      </div>
    </>
  );
}
