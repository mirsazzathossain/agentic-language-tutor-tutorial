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
import { submitOnboarding } from "@/lib/api";
import { INITIAL_STATE, TOTAL_STEPS, type OnboardingState } from "@/components/onboarding/types";

export default function Home() {
  const [step, setStep] = useState(1);
  const [state, setState] = useState<OnboardingState>(INITIAL_STATE);
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);

  const update = (changes: Partial<OnboardingState>) => setState((prev) => ({ ...prev, ...changes }));

  const canProceed: Record<number, boolean> = {
    1: state.nativeLanguage.trim().length > 0,
    2: !!state.purpose || state.purposeDetail.trim().length > 0,
    3: state.interests.length > 0,
    4: true,
    5: !!state.timeBudget && !!state.targetTimeframe && state.skillEmphasis.length > 0,
    6: !!state.selfReportedLevel,
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    try {
      await submitOnboarding(state as unknown as Record<string, unknown>);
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
          {step === 1 && <LanguageSelect state={state} onChange={update} />}
          {step === 2 && <PurposeSelect state={state} onChange={update} />}
          {step === 3 && <InterestsSelect state={state} onChange={update} />}
          {step === 4 && <ExperienceForm state={state} onChange={update} />}
          {step === 5 && <LearningPlan state={state} onChange={update} />}
          {step === 6 && <LevelSelect state={state} onChange={update} />}
          {isResults && <ProfileSummary state={state} onSubmit={handleSubmit} submitting={submitting} submitted={submitted} />}
          {!isResults && (
            <NavButtons onBack={step > 1 ? () => setStep(step - 1) : undefined}
              onNext={() => setStep(step + 1)}
              nextLabel={step === TOTAL_STEPS ? "See my profile →" : "Continue →"}
              nextDisabled={!canProceed[step]} showBack={step > 1} />
          )}
          {isResults && (
            <div className="flex justify-end gap-3 mt-4">
              <button onClick={() => { setState(INITIAL_STATE); setStep(1); setSubmitted(false); }}
                className="rounded-xl border border-zinc-300 px-5 py-3 text-sm font-bold text-zinc-700 hover:border-zinc-400 transition">
                ↺ Start over
              </button>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
