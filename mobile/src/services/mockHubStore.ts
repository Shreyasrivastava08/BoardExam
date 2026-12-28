/**
 * AsyncStorage persistence for downloaded RAG mocks, seen question IDs, and completion.
 */
import AsyncStorage from '@react-native-async-storage/async-storage';
import type { MockPaper } from './mockEngineClient';

const SAVED_MOCKS_KEY = '@boardexam/saved_rag_mocks';
const COMPLETED_KEY = '@boardexam/completed_mocks';
const SEEN_IDS_PREFIX = '@boardexam/seen_qids/';

export async function getSavedRagMocks(): Promise<MockPaper[]> {
  const raw = await AsyncStorage.getItem(SAVED_MOCKS_KEY);
  return raw ? (JSON.parse(raw) as MockPaper[]) : [];
}

export async function saveRagMock(paper: MockPaper): Promise<void> {
  const existing = await getSavedRagMocks();
  const next = [paper, ...existing.filter((m) => m.paper_id !== paper.paper_id)];
  await AsyncStorage.setItem(SAVED_MOCKS_KEY, JSON.stringify(next));
}

export async function getCompletedMocks(): Promise<string[]> {
  const raw = await AsyncStorage.getItem(COMPLETED_KEY);
  return raw ? (JSON.parse(raw) as string[]) : [];
}

export async function markMockCompleted(mockId: string): Promise<string[]> {
  const current = await getCompletedMocks();
  const next = Array.from(new Set([...current, mockId]));
  await AsyncStorage.setItem(COMPLETED_KEY, JSON.stringify(next));
  return next;
}

export async function getSeenQuestionIds(subjectId: string): Promise<string[]> {
  const raw = await AsyncStorage.getItem(`${SEEN_IDS_PREFIX}${subjectId}`);
  return raw ? (JSON.parse(raw) as string[]) : [];
}

export async function recordSeenQuestionIds(subjectId: string, ids: string[]): Promise<void> {
  const current = await getSeenQuestionIds(subjectId);
  const next = Array.from(new Set([...current, ...ids]));
  await AsyncStorage.setItem(`${SEEN_IDS_PREFIX}${subjectId}`, JSON.stringify(next));
}

export function adaptFactoryMockToPaper(raw: Record<string, unknown>): MockPaper {
  const sectionsRaw = (raw.sections as Array<Record<string, unknown>>) || [];
  const adaptQ = (q: Record<string, unknown>) => ({
    id: String(q.id || ''),
    cluster_id: String(q.cluster_id || q.id || ''),
    subject: String(raw.subject || q.subject || ''),
    text: String(q.question_text || q.text || ''),
    marks: Number(q.marks || 1),
    unit: String(q.unit || 'General'),
    question_type: String(q.question_type || 'mcq'),
    bloom_level: String(q.bloom_level || 'Understand'),
    difficulty: String(q.difficulty || 'Medium'),
    is_synthetic: q.source_type === 'rag_generated' || q.source_type === 'practice',
    options: (q.options as string[]) || [],
    answer_key: {
      steps: ((q.solution_steps as string[]) || []).map((s, i) => ({
        step_number: i + 1, explanation: s, formula_or_equation: '', step_marks: 1,
      })),
      final_answer: String(q.correct_answer || ''),
      is_numerical: false,
      verification: {
        status: (q.verified ? 'verified' : 'not_applicable') as 'verified' | 'not_applicable',
        verifier_method: (q.verified ? 'sympy' : 'none') as 'sympy' | 'none',
        notes: String(q.quick_tip || ''),
      },
    },
  });
  return {
    paper_id: String(raw.mock_id || raw.paper_id || 'mock'),
    subject: String(raw.subject || ''),
    total_marks: Number(raw.total_marks || 70),
    total_minutes: Number(raw.duration_min || raw.total_minutes || 195),
    reading_minutes: Number(raw.reading_min || raw.reading_minutes || 15),
    writing_minutes: Number(raw.writing_min || raw.writing_minutes || 180),
    negative_marking: 0,
    sections: sectionsRaw.map((sec) => ({
      code: String(sec.code || 'A'),
      title: String(sec.title || 'Section'),
      question_type: String(sec.question_type || 'mcq'),
      marks_per_question: Number(sec.marks_per_question || 1),
      total_marks: Number(sec.total_marks || 0),
      questions: ((sec.questions as Array<Record<string, unknown>>) || []).map(adaptQ),
      or_slots: ((sec.or_slots as Array<Record<string, unknown>>) || []).map((sl) => ({
        slot_number: Number(sl.slot_number || 1),
        marks: Number(sl.marks || 5),
        primary: adaptQ(sl.primary as Record<string, unknown>),
        alternative: adaptQ(sl.alternative as Record<string, unknown>),
      })),
    })),
    difficulty_summary: {},
    unit_coverage: {},
  };
}
