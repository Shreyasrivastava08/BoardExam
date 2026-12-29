/**
 * UPMSP Class 12 readiness calculator (passing & distinction targets).
 */
import readinessConfig from '../data/readinessConfig.json';
import type { ReadinessSummary } from '../types/v2Upgrades';

interface SubjectRule {
  label: string;
  theoryMax: number;
  practicalMax: number;
  passTheory: number;
  passPractical: number;
  hasPractical: boolean;
}

export interface SubjectScoreInput {
  subject: string;
  theoryMarks: number;
  practicalMarks?: number;
}

export interface OverallReadinessSummary {
  subjects: ReadinessSummary[];
  totalObtained: number;
  totalMax: number;
  overallPct: number;
  passingCount: number;
  distinctionCount: number;
  allPassing: boolean;
  isDistinction: boolean;
  distinctionTargetPct: number;
}

const RULES = readinessConfig.subjects as Record<string, SubjectRule>;
const DISTINCTION_PCT = readinessConfig.distinctionPct;

const DEFAULT_RULE: SubjectRule = {
  label: 'Subject',
  theoryMax: 100,
  practicalMax: 0,
  passTheory: 33,
  passPractical: 0,
  hasPractical: false,
};

function clamp(value: number, max: number): number {
  if (!Number.isFinite(value)) return 0;
  return Math.max(0, Math.min(max, value));
}

function roundOneDecimal(value: number): number {
  return Math.round(value * 10) / 10;
}

export function computeSubjectReadiness(
  subject: string,
  theoryMarks: number,
  practicalMarks = 0
): ReadinessSummary {
  const rule = RULES[subject] ?? DEFAULT_RULE;
  const theory = clamp(theoryMarks, rule.theoryMax);
  const practical = rule.hasPractical ? clamp(practicalMarks, rule.practicalMax) : 0;
  const totalMax = rule.theoryMax + rule.practicalMax;
  const totalPct = totalMax > 0 ? roundOneDecimal(((theory + practical) / totalMax) * 100) : 0;

  const isPassing = rule.hasPractical
    ? theory >= rule.passTheory && practical >= rule.passPractical
    : theory >= rule.passTheory;

  const isDistinction = isPassing && totalPct >= DISTINCTION_PCT;

  return {
    subject,
    theoryMarks: theory,
    theoryMax: rule.theoryMax,
    practicalMarks: practical,
    practicalMax: rule.practicalMax,
    passTheory: rule.passTheory,
    passPractical: rule.passPractical,
    totalPct,
    isPassing,
    isDistinction,
  };
}

export function computeOverallReadiness(scores: SubjectScoreInput[]): OverallReadinessSummary {
  const subjects = scores.map((s) =>
    computeSubjectReadiness(s.subject, s.theoryMarks, s.practicalMarks ?? 0)
  );
  const totalObtained = subjects.reduce((sum, s) => sum + s.theoryMarks + s.practicalMarks, 0);
  const totalMax = subjects.reduce((sum, s) => sum + s.theoryMax + s.practicalMax, 0);
  const overallPct = totalMax > 0 ? roundOneDecimal((totalObtained / totalMax) * 100) : 0;
  const passingCount = subjects.filter((s) => s.isPassing).length;
  const distinctionCount = subjects.filter((s) => s.isDistinction).length;
  const allPassing = subjects.length > 0 && passingCount === subjects.length;

  return {
    subjects,
    totalObtained,
    totalMax,
    overallPct,
    passingCount,
    distinctionCount,
    allPassing,
    isDistinction: allPassing && overallPct >= DISTINCTION_PCT,
    distinctionTargetPct: DISTINCTION_PCT,
  };
}
