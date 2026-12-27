/**
 * Typed Expo client for the Phase 2 Cloud FastAPI mock engine.
 * Keeps answer_key hidden during timed mocks; reveals steps & badges on review.
 */

export interface SolutionStep {
  step_number: number;
  explanation: string;
  formula_or_equation: string;
  step_marks: number;
}

export interface VerificationResult {
  status: 'verified' | 'needs_review' | 'not_applicable';
  verifier_method: 'sympy' | 'none';
  expected_value?: string | null;
  computed_value?: string | null;
  notes: string;
}

export interface AnswerKey {
  steps: SolutionStep[];
  final_answer: string;
  is_numerical: boolean;
  verification: VerificationResult;
}

export interface MockQuestion {
  id: string;
  cluster_id: string;
  subject: string;
  text: string;
  marks: number;
  unit: string;
  question_type: string;
  bloom_level: string;
  difficulty: 'Easy' | 'Medium' | 'Hard' | string;
  is_synthetic: boolean;
  options?: string[];
  answer_index?: number | null;
  answer_key?: AnswerKey | null;
}

export interface OrSlot {
  slot_number: number;
  marks: number;
  primary: MockQuestion;
  alternative: MockQuestion;
}

export interface MockSection {
  code: string;
  title: string;
  question_type: string;
  marks_per_question: number;
  total_marks: number;
  questions: MockQuestion[];
  or_slots: OrSlot[];
}

export interface MockPaper {
  paper_id: string;
  subject: string;
  total_marks: number;
  total_minutes: number;
  reading_minutes: number;
  writing_minutes: number;
  negative_marking: number;
  sections: MockSection[];
  difficulty_summary: Record<string, number>;
  unit_coverage: Record<string, number>;
}

export interface MockRequest {
  subject: string;
  user_id?: string;
  solved_question_ids?: string[];
  difficulty_ratios?: { Easy: number; Medium: number; Hard: number };
  tolerance?: number;
  allow_synthetic_fill?: boolean;
}

const OFFLINE_MOCK_REGISTRY: Record<string, () => MockPaper[]> = {};

export function registerOfflineMocks(subjectId: string, loader: () => MockPaper[]): void {
  OFFLINE_MOCK_REGISTRY[subjectId] = loader;
}

export function getOfflineMock(subjectId: string, index = 0): MockPaper | null {
  const loader = OFFLINE_MOCK_REGISTRY[subjectId];
  if (!loader) return null;
  const list = loader();
  return list[index % list.length] ?? null;
}

export function getReviewAnswerKey(
  question: MockQuestion,
  isReviewMode: boolean
): AnswerKey | null {
  if (!isReviewMode || !question.answer_key) return null;
  return question.answer_key;
}

export async function generateMockPaper(
  request: MockRequest,
  apiBaseUrl?: string
): Promise<MockPaper | null> {
  if (apiBaseUrl) {
    try {
      const res = await fetch(`${apiBaseUrl.replace(/\/$/, '')}/api/v1/mocks/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(request),
      });
      if (res.ok) return (await res.json()) as MockPaper;
    } catch {
      // Offline fallback below
    }
  }
  return getOfflineMock(request.subject);
}

export async function markQuestionsSolved(
  apiBaseUrl: string,
  userId: string,
  questionIds: string[],
  clusterIds: string[] = []
): Promise<boolean> {
  try {
    const res = await fetch(`${apiBaseUrl.replace(/\/$/, '')}/api/v1/progress/mark-solved`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: userId, question_ids: questionIds, cluster_ids: clusterIds }),
    });
    return res.ok;
  } catch {
    return false;
  }
}
