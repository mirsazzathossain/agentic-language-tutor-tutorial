import { Chip } from "./Chip";
import { TOTAL_STEPS, type Skill, type StepProps } from "./types";

export function LearningPlan({ state, onChange, t }: StepProps) {
  const toggleSkill = (skill: Skill) => {
    const cur = state.skillEmphasis;
    onChange({ skillEmphasis: cur.includes(skill) ? cur.filter((s) => s !== skill) : [...cur, skill] });
  };
  return (
    <>
      <p className="text-xs font-mono uppercase tracking-wider text-violet-600 font-semibold mb-2">Step 5 of {TOTAL_STEPS}</p>
      <h1 className="text-3xl font-serif font-semibold mb-2 text-zinc-900">{t("How should we pace you?")}</h1>
      <p className="text-sm text-zinc-500 mb-6 max-w-md">{t("We will shape lesson length and intensity around your schedule.")}</p>
      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">{t("Daily time budget")}</p>
      <div className="flex flex-wrap gap-2 mb-6">
        {[10, 15, 30, 45, 60].map((m) => (
          <Chip key={m} selected={state.timeBudget === m} onClick={() => onChange({ timeBudget: m })}>{m} min</Chip>
        ))}
      </div>
      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">{t("Target timeframe")}</p>
      <div className="flex flex-wrap gap-2 mb-6">
        {["1 month", "3 months", "6 months", "1 year", "No rush"].map((tf) => (
          <Chip key={tf} selected={state.targetTimeframe === tf} onClick={() => onChange({ targetTimeframe: tf })}>{t(tf)}</Chip>
        ))}
      </div>
      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">{t("Skills to emphasize (pick one or more)")}</p>
      <div className="flex flex-wrap gap-2 mb-6">
        {(["speaking", "listening", "reading", "writing"] as Skill[]).map((s) => (
          <Chip key={s} selected={state.skillEmphasis.includes(s)} onClick={() => toggleSkill(s)}>{t(s.charAt(0).toUpperCase() + s.slice(1))}</Chip>
        ))}
      </div>
      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">{t("Academic background")}</p>
      <input type="text" value={state.academicBackground} onChange={(e) => onChange({ academicBackground: e.target.value })}
        placeholder={t("e.g. BSc in Computer Science, High school student...")}
        className="w-full rounded-xl border border-zinc-300 bg-zinc-50 px-4 py-3 text-sm text-zinc-800 outline-none focus:border-violet-500" />
    </>
  );
}
