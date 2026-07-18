"use client";
import { useState } from "react";
import { Card } from "@/components/onboarding/Card";
import { StepIndicator } from "@/components/onboarding/StepIndicator";
import { NavButtons } from "@/components/onboarding/NavButtons";
import { LanguageSelect } from "@/components/onboarding/LanguageSelect";
import { PurposeSelect } from "@/components/onboarding/PurposeSelect";
import { InterestsSelect } from "@/components/onboarding/InterestsSelect";
import { ExperienceForm } from "@/components/onboarding/ExperienceForm";
import { LearningPlan } from "@/components/onboarding/LearningPlan";
import { LevelSelect } from "@/components/onboarding/LevelSelect";
import { ProfileSummary } from "@/components/onboarding/ProfileSummary";
import { translateStrings, submitOnboarding } from "@/lib/api";
import { UI_STRINGS } from "@/lib/i18n";
import { INITIAL_STATE, TOTAL_STEPS, type OnboardingState } from "@/components/onboarding/types";

export default function Home() {
  const [step, setStep] = useState(1);
  const [state, setState] = useState<OnboardingState>(INITIAL_STATE);
  const [translations, setTranslations] = useState<Record<string, string>>({});
  const [translating, setTranslating] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [welcome, setWelcome] = useState("");

  const t = (english: string) => translations[english] || english;
  const update = (changes: Partial<OnboardingState>) => setState((prev) => ({ ...prev, ...changes }));

  const canProceed: Record<number, boolean> = {
    1: state.nativeLanguage.trim().length > 0,
    2: !!state.purpose || state.purposeDetail.trim().length > 0,
    3: state.interests.length > 0,
    4: true,
    5: !!state.timeBudget && !!state.targetTimeframe && state.skillEmphasis.length > 0,
    6: !!state.selfReportedLevel,
  };

  const handleNext = async () => {
    if (step === 1 && state.nativeLanguage.toLowerCase() !== "english") {
      setTranslating(true);
      const result = await translateStrings(state.nativeLanguage, UI_STRINGS);
      setTranslations(result);
      setTranslating(false);
    }
    setStep(step + 1);
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    try {
      const result = await submitOnboarding(state as unknown as Record<string, unknown>);
      setWelcome(result.welcome || "");
      setSubmitted(true);
    } catch (err) {
      console.error("Submit failed:", err);
      alert("Failed to submit. Is the backend running?");
    } finally {
      setSubmitting(false);
    }
  };

  const isResults = step > TOTAL_STEPS;

  return (
    <div className="min-h-screen bg-[#1a1530] flex justify-center px-4 py-8">
      <div className="w-full max-w-xl">
        <StepIndicator current={isResults ? TOTAL_STEPS : step} total={TOTAL_STEPS} />
        <Card>
          {translating && (
            <div className="flex items-center gap-2 text-sm text-zinc-400 mb-4">
              <span className="inline-block w-4 h-4 border-2 border-violet-400 border-t-transparent rounded-full animate-spin" />
              Translating...
            </div>
          )}
          {step === 1 && <LanguageSelect state={state} onChange={update} t={t} />}
          {step === 2 && <PurposeSelect state={state} onChange={update} t={t} />}
          {step === 3 && <InterestsSelect state={state} onChange={update} t={t} />}
          {step === 4 && <ExperienceForm state={state} onChange={update} t={t} />}
          {step === 5 && <LearningPlan state={state} onChange={update} t={t} />}
          {step === 6 && <LevelSelect state={state} onChange={update} t={t} />}
          {isResults && <ProfileSummary state={state} t={t} onSubmit={handleSubmit}
            submitting={submitting} submitted={submitted} welcome={welcome} />}
          {!isResults && (
            <NavButtons onBack={step > 1 ? () => setStep(step - 1) : undefined}
              onNext={handleNext}
              nextLabel={step === TOTAL_STEPS ? t("See my profile →") : t("Continue →")}
              backLabel={t("← Back")}
              nextDisabled={!canProceed[step] || translating} showBack={step > 1} />
          )}
          {isResults && submitted && (
            <div className="flex justify-end mt-4">
              <button onClick={() => {
                setState(INITIAL_STATE); setTranslations({}); setStep(1);
                setSubmitted(false); setWelcome("");
              }} className="rounded-xl border border-zinc-300 px-5 py-3 text-sm font-bold text-zinc-700 hover:border-zinc-400 transition">
                {"↺ "}{t("Start over")}
              </button>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
