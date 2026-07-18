import type { OnboardingState } from "./types";

function SummaryBox({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-zinc-200 bg-zinc-50 p-3">
      <p className="text-[10px] font-mono uppercase tracking-wider text-zinc-400 mb-1">{label}</p>
      <p className="text-sm font-bold text-zinc-800">{value}</p>
    </div>
  );
}

type Props = {
  state: OnboardingState;
  onSubmit?: () => void;
  submitting?: boolean;
  submitted?: boolean;
};

export function ProfileSummary({ state: s, onSubmit, submitting, submitted }: Props) {
  return (
    <>
      <p className="text-xs font-mono uppercase tracking-wider text-violet-600 font-semibold mb-2">Your profile is ready</p>
      <h1 className="text-3xl font-serif font-semibold mb-2 text-zinc-900">Here is your learner profile</h1>
      <p className="text-sm text-zinc-500 mb-6 max-w-md">Review everything below, then submit.</p>
      <div className="grid grid-cols-2 gap-3 mb-6">
        <SummaryBox label="Purpose" value={s.purpose || s.purposeDetail || "—"} />
        <SummaryBox label="Native Language" value={s.nativeLanguage || "—"} />
        <SummaryBox label="Time Budget" value={s.timeBudget ? `${s.timeBudget} min/day` : "—"} />
        <SummaryBox label="Timeframe" value={s.targetTimeframe || "—"} />
        <SummaryBox label="Background" value={s.academicBackground || "—"} />
        <SummaryBox label="Level" value={s.selfReportedLevel?.toUpperCase() || "—"} />
      </div>
      {s.interests.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-6">
          {s.interests.map((id) => (
            <span key={id} className="rounded-full bg-indigo-900 text-white px-3 py-1.5 text-xs font-semibold">{id}</span>
          ))}
        </div>
      )}
      {onSubmit && (
        <button onClick={onSubmit} disabled={submitting || submitted}
          className={`w-full rounded-xl px-5 py-3 text-sm font-bold transition ${
            submitted ? "bg-green-600 text-white" : submitting ? "bg-zinc-300 text-zinc-500 cursor-wait" : "bg-violet-600 text-white hover:bg-violet-700"
          }`}>
          {submitted ? "✓ Profile submitted!" : submitting ? "Submitting..." : "Submit profile →"}
        </button>
      )}
    </>
  );
}
