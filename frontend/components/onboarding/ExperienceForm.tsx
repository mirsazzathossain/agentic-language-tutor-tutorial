import { Chip } from "./Chip";
import { TOTAL_STEPS, type StepProps } from "./types";

const LESSON_OPTIONS = [
  { id: "conversation", emoji: "🗣️", label: "Conversation practice" }, { id: "grammar", emoji: "📐", label: "Grammar drills" },
  { id: "vocabulary", emoji: "📖", label: "Vocabulary building" }, { id: "reading", emoji: "📄", label: "Reading passages" },
  { id: "listening", emoji: "🎧", label: "Listening exercises" }, { id: "writing", emoji: "✍️", label: "Writing prompts" },
  { id: "roleplay", emoji: "🎭", label: "Role-play scenarios" }, { id: "flashcards", emoji: "🃏", label: "Flashcards & quizzes" },
];

export function ExperienceForm({ state, onChange, t }: StepProps) {
  const toggle = (id: string) => {
    const cur = state.lessonTypes;
    onChange({ lessonTypes: cur.includes(id) ? cur.filter((x) => x !== id) : [...cur, id] });
  };
  return (
    <>
      <p className="text-xs font-mono uppercase tracking-wider text-violet-600 font-semibold mb-2">Step 4 of {TOTAL_STEPS}</p>
      <h1 className="text-3xl font-serif font-semibold mb-2 text-zinc-900">{t("Tried learning before?")}</h1>
      <p className="text-sm text-zinc-500 mb-6 max-w-md">{t("No wrong answers. Knowing what worked and what didn't helps us avoid repeating the same mistakes.")}</p>
      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">{t("Prior apps or tutors")}</p>
      <input type="text" value={state.priorExperience} onChange={(e) => onChange({ priorExperience: e.target.value })}
        placeholder={t("e.g. Duolingo for 3 months, a private tutor...")} className="w-full rounded-xl border border-zinc-300 bg-zinc-50 px-4 py-3 text-sm text-zinc-800 outline-none focus:border-violet-500 mb-4" />
      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">{t("What problems did you face?")}</p>
      <textarea value={state.problemsFaced} onChange={(e) => onChange({ problemsFaced: e.target.value })}
        placeholder={t("e.g. Got bored with repetitive exercises, couldn't practice speaking...")} rows={2}
        className="w-full rounded-xl border border-zinc-300 bg-zinc-50 px-4 py-3 text-sm text-zinc-800 outline-none focus:border-violet-500 mb-4 resize-none" />
      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">{t("What are you looking for now?")}</p>
      <textarea value={state.lookingFor} onChange={(e) => onChange({ lookingFor: e.target.value })}
        placeholder={t("e.g. More real conversation, less boring grammar tables...")} rows={2}
        className="w-full rounded-xl border border-zinc-300 bg-zinc-50 px-4 py-3 text-sm text-zinc-800 outline-none focus:border-violet-500 mb-6 resize-none" />
      <p className="text-xs font-mono uppercase tracking-wider text-zinc-400 font-semibold mb-3">{t("What lesson types interest you?")}</p>
      <div className="flex flex-wrap gap-2">
        {LESSON_OPTIONS.map((o) => (
          <Chip key={o.id} selected={state.lessonTypes.includes(o.id)} onClick={() => toggle(o.id)}>
            <span className="mr-1">{o.emoji}</span> {t(o.label)}
          </Chip>
        ))}
      </div>
    </>
  );
}
