import { Chip } from "./Chip";
import { TOTAL_STEPS, type Purpose, type StepProps } from "./types";

const OPTIONS: { value: Purpose; emoji: string; label: string }[] = [
  { value: "travel", emoji: "✈️", label: "Travel" },
  { value: "social", emoji: "💬", label: "Social / Making friends" },
  { value: "shopping", emoji: "🛍️", label: "Shopping / Daily life" },
  { value: "education", emoji: "🎓", label: "Education / Academic" },
  { value: "corporate", emoji: "💼", label: "Corporate / Professional" },
  { value: "relocation", emoji: "🏠", label: "Moving to a new country" },
  { value: "media", emoji: "🎬", label: "Movies, music & media" },
  { value: "hobby", emoji: "🧠", label: "Just for fun / Hobby" },
];

export function PurposeSelect({ state, onChange, t }: StepProps) {
  return (
    <>
      <p className="text-xs font-mono uppercase tracking-wider text-violet-600 font-semibold mb-2">Step 2 of {TOTAL_STEPS}</p>
      <h1 className="text-3xl font-serif font-semibold mb-2 text-zinc-900">{t("Why are you learning?")}</h1>
      <p className="text-sm text-zinc-500 mb-6 max-w-md">{t("This helps us shape your lessons around real situations you will actually use.")}</p>
      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">{t("Purpose")}</p>
      <div className="flex flex-wrap gap-2 mb-6">
        {OPTIONS.map((opt) => (
          <Chip key={opt.value} selected={state.purpose === opt.value} onClick={() => onChange({ purpose: opt.value })}>
            <span className="mr-1">{opt.emoji}</span> {t(opt.label)}
          </Chip>
        ))}
      </div>
      <input type="text" value={state.purposeDetail} onChange={(e) => onChange({ purposeDetail: e.target.value })}
        placeholder={t("Or describe in your own words...")}
        className="w-full rounded-xl border border-zinc-300 bg-zinc-50 px-4 py-3 text-sm text-zinc-800 outline-none focus:border-violet-500" />
    </>
  );
}
