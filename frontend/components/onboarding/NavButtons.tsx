export function NavButtons({ onBack, onNext, nextLabel = "Continue →", backLabel = "← Back", nextDisabled = false, showBack = true }: {
  onBack?: () => void; onNext: () => void; nextLabel?: string; backLabel?: string; nextDisabled?: boolean; showBack?: boolean;
}) {
  return (
    <div className="flex justify-end gap-3 mt-6">
      {showBack && onBack && (
        <button onClick={onBack} className="rounded-xl border border-zinc-300 px-5 py-3 text-sm font-bold text-zinc-700 hover:border-zinc-400 transition">{backLabel}</button>
      )}
      <button onClick={onNext} disabled={nextDisabled}
        className="rounded-xl bg-violet-600 px-5 py-3 text-sm font-bold text-white hover:bg-violet-700 transition disabled:bg-zinc-300 disabled:text-zinc-500 disabled:cursor-not-allowed">
        {nextLabel}
      </button>
    </div>
  );
}
