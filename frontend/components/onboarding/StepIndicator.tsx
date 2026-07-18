export function StepIndicator({ current, total }: { current: number; total: number }) {
  return (
    <div className="flex items-center gap-2 mb-6">
      <span className="text-xs font-mono uppercase tracking-widest text-violet-400">Language Tutor</span>
      <div className="flex-1" />
      <div className="flex gap-2">
        {Array.from({ length: total }, (_, i) => {
          const step = i + 1;
          return (
            <div key={step}
              className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-mono font-bold transition-all ${
                step === current ? "bg-blue-500 text-white scale-105 -rotate-6"
                : step < current ? "border-2 border-blue-500 text-blue-400"
                : "border-2 border-zinc-600 text-zinc-500"
              }`}>{step}</div>
          );
        })}
      </div>
    </div>
  );
}
