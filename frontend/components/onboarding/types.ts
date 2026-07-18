export type Purpose = "travel" | "social" | "shopping" | "education" | "corporate" | "relocation" | "media" | "hobby" | null;
export type Skill = "speaking" | "listening" | "reading" | "writing";

export interface OnboardingState {
  purpose: Purpose;
  purposeDetail: string;
  nativeLanguage: string;
  interests: string[];
  priorExperience: string;
  problemsFaced: string;
  lookingFor: string;
  lessonTypes: string[];
  timeBudget: number | null;
  targetTimeframe: string | null;
  skillEmphasis: Skill[];
  academicBackground: string;
  selfReportedLevel: string | null;
}

export const INITIAL_STATE: OnboardingState = {
  purpose: null, purposeDetail: "", nativeLanguage: "", interests: [],
  priorExperience: "", problemsFaced: "", lookingFor: "", lessonTypes: [],
  timeBudget: null, targetTimeframe: null, skillEmphasis: [],
  academicBackground: "", selfReportedLevel: null,
};

export const TOTAL_STEPS = 6;

export type StepProps = {
  state: OnboardingState;
  onChange: (updates: Partial<OnboardingState>) => void;
  t: (english: string) => string;
};
