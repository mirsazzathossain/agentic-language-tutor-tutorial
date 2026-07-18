export function Card({ children }: { children: React.ReactNode }) {
  return (
    <div className="relative bg-white rounded-2xl p-8 shadow-2xl overflow-hidden">
      <div className="absolute top-0 left-0 right-0 h-1.5 bg-gradient-to-r from-violet-500 to-blue-500" />
      {children}
    </div>
  );
}
