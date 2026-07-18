import { Chip } from "./Chip";
import { TOTAL_STEPS, type StepProps } from "./types";

const OPTIONS = [
  { id: "comedy", emoji: "😂", label: "Comedy & Memes" }, { id: "gaming", emoji: "🎮", label: "Gaming" },
  { id: "music", emoji: "🎵", label: "Music & Dance" }, { id: "fitness", emoji: "🏋️", label: "Fitness & Sports" },
  { id: "food", emoji: "🍜", label: "Cooking & Food" }, { id: "travel", emoji: "✈️", label: "Travel & Vlogs" },
  { id: "tech", emoji: "📱", label: "Tech & Gadgets" }, { id: "fashion", emoji: "👗", label: "Fashion & Beauty" },
  { id: "news", emoji: "📰", label: "News & Commentary" }, { id: "diy", emoji: "🧰", label: "DIY & Crafts" },
  { id: "books", emoji: "📚", label: "Books & Literature" }, { id: "movies", emoji: "🎬", label: "Movies & TV" },
];

export function InterestsSelect({ state, onChange, t }: StepProps) {
  const toggle = (id: string) => {
    const cur = state.interests;
    onChange({ interests: cur.includes(id) ? cur.filter((x) => x !== id) : [...cur, id] });
  };
  return (
    <>
      <p className="text-xs font-mono uppercase tracking-wider text-violet-600 font-semibold mb-2">Step 3 of {TOTAL_STEPS}</p>
      <h1 className="text-3xl font-serif font-semibold mb-2 text-zinc-900">{t("What are you into?")}</h1>
      <p className="text-sm text-zinc-500 mb-6 max-w-md">{t("Pick the topics you care about most. We will build vocabulary and examples around these.")}</p>
      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">{t("Select all that apply")}</p>
      <div className="flex flex-wrap gap-2 mb-2">
        {OPTIONS.map((o) => (
          <Chip key={o.id} selected={state.interests.includes(o.id)} onClick={() => toggle(o.id)}>
            <span className="mr-1">{o.emoji}</span> {t(o.label)}
          </Chip>
        ))}
      </div>
      {state.interests.length > 0 && <p className="text-xs text-zinc-400 mt-2">{state.interests.length} {t("selected")}</p>}
    </>
  );
}
