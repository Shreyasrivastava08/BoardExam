/**
 * Local Mistake Log & Leitner Spaced-Repetition Store (Boxes 1..4).
 * Interval progression: 1d -> 3d -> 7d -> 14d.
 */
import AsyncStorage from '@react-native-async-storage/async-storage';
import type { MistakeRecord } from '../types/v2Upgrades';

export const MISTAKE_LOG_STORAGE_KEY = '@boardexam/mistake_log_v1';

const BOX_INTERVAL_DAYS: Record<1 | 2 | 3 | 4, number> = {
  1: 1,
  2: 3,
  3: 7,
  4: 14,
};

export interface MistakeLogInput {
  questionId: string;
  subject: string;
  prompt: string;
  options: string[];
  correctAnswer: string;
  explanation?: string;
  source: 'mcq' | 'mock';
}

export interface MistakeStats {
  total: number;
  dueNow: number;
  mastered: number;
  byBox: Record<1 | 2 | 3 | 4, number>;
  bySubject: Record<string, number>;
}

function addDaysIso(days: number): string {
  return new Date(Date.now() + days * 24 * 60 * 60 * 1000).toISOString();
}

export async function getAllMistakes(): Promise<MistakeRecord[]> {
  try {
    const raw = await AsyncStorage.getItem(MISTAKE_LOG_STORAGE_KEY);
    return raw ? (JSON.parse(raw) as MistakeRecord[]) : [];
  } catch {
    return [];
  }
}

async function saveAllMistakes(records: MistakeRecord[]): Promise<void> {
  await AsyncStorage.setItem(MISTAKE_LOG_STORAGE_KEY, JSON.stringify(records));
}

export async function logMistake(input: MistakeLogInput): Promise<MistakeRecord> {
  const records = await getAllMistakes();
  const idx = records.findIndex((r) => r.questionId === input.questionId);
  const nextReviewAt = addDaysIso(BOX_INTERVAL_DAYS[1]);

  if (idx >= 0) {
    const existing = records[idx];
    const updated: MistakeRecord = {
      ...existing,
      ...input,
      wrongCount: existing.wrongCount + 1,
      box: 1,
      nextReviewAt,
    };
    records[idx] = updated;
    await saveAllMistakes(records);
    return updated;
  }

  const created: MistakeRecord = {
    ...input,
    wrongCount: 1,
    box: 1,
    nextReviewAt,
  };
  await saveAllMistakes([created, ...records]);
  return created;
}

export async function markReviewed(
  questionId: string,
  correct: boolean
): Promise<MistakeRecord | null> {
  const records = await getAllMistakes();
  const idx = records.findIndex((r) => r.questionId === questionId);
  if (idx < 0) return null;

  const existing = records[idx];
  const nextBox = (correct ? Math.min(4, existing.box + 1) : 1) as 1 | 2 | 3 | 4;
  const updated: MistakeRecord = {
    ...existing,
    box: nextBox,
    wrongCount: correct ? existing.wrongCount : existing.wrongCount + 1,
    nextReviewAt: addDaysIso(BOX_INTERVAL_DAYS[nextBox]),
  };
  records[idx] = updated;
  await saveAllMistakes(records);
  return updated;
}

export async function getDueMistakes(limit?: number): Promise<MistakeRecord[]> {
  const now = Date.now();
  const due = (await getAllMistakes())
    .filter((r) => Date.parse(r.nextReviewAt) <= now)
    .sort((a, b) => Date.parse(a.nextReviewAt) - Date.parse(b.nextReviewAt));
  return typeof limit === 'number' ? due.slice(0, Math.max(0, limit)) : due;
}

export async function getMistakeStats(): Promise<MistakeStats> {
  const records = await getAllMistakes();
  const now = Date.now();
  const byBox: Record<1 | 2 | 3 | 4, number> = { 1: 0, 2: 0, 3: 0, 4: 0 };
  const bySubject: Record<string, number> = {};
  let dueNow = 0;

  for (const r of records) {
    byBox[r.box] = (byBox[r.box] ?? 0) + 1;
    bySubject[r.subject] = (bySubject[r.subject] ?? 0) + 1;
    if (Date.parse(r.nextReviewAt) <= now) dueNow += 1;
  }

  return {
    total: records.length,
    dueNow,
    mastered: byBox[4],
    byBox,
    bySubject,
  };
}
