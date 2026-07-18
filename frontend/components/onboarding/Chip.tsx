export function Chip({ selected, onClick, children }: { selected: boolean; onClick: () => void; children: React.ReactNode }) {
  return (
    <button onClick={onClick}
      className={`rounded-full border px-4 py-2 text-sm font-semibold transition-all ${
        selected ? "border-indigo-600 bg-indigo-600 text-white" : "border-zinc-300 bg-zinc-100 text-zinc-800 hover:border-zinc-400"
      }`}>
      {children}
    </button>
  );
}
