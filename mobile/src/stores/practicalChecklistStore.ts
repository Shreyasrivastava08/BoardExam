/**
 * AsyncStorage-backed 30-mark practical exam checklist and self-rating store.
 */
import AsyncStorage from '@react-native-async-storage/async-storage';
import checklistData from '../data/practicalChecklist.json';
import type { PracticalChecklistItem } from '../types/v2Upgrades';

export const PRACTICAL_CHECKED_KEY = '@boardexam/practical_checklist_v1';
export const PRACTICAL_SCORES_KEY = '@boardexam/practical_scores_v1';

export interface PracticalChecklistMeta {
  windowLabelHi: string;
  maxScore: number;
  passScore: number;
  items: PracticalChecklistItem[];
}

export interface PracticalSubjectProgress {
  subject: string;
  totalItems: number;
  checkedCount: number;
  completionPct: number;
  selfScore: number;
  maxScore: number;
  isPassing: boolean;
}

const DATA = checklistData as PracticalChecklistMeta;

export function getPracticalMeta(): PracticalChecklistMeta {
  return DATA;
}

export async function getCheckedIds(): Promise<string[]> {
  try {
    const raw = await AsyncStorage.getItem(PRACTICAL_CHECKED_KEY);
    return raw ? (JSON.parse(raw) as string[]) : [];
  } catch {
    return [];
  }
}

export async function getPracticalChecklist(subject?: string): Promise<PracticalChecklistItem[]> {
  const checkedSet = new Set(await getCheckedIds());
  const filtered = subject ? DATA.items.filter((i) => i.subject === subject) : DATA.items;
  return filtered.map((item) => ({ ...item, checked: checkedSet.has(item.id) }));
}

export async function togglePracticalItem(itemId: string): Promise<string[]> {
  const current = await getCheckedIds();
  const next = current.includes(itemId)
    ? current.filter((id) => id !== itemId)
    : [...current, itemId];
  await AsyncStorage.setItem(PRACTICAL_CHECKED_KEY, JSON.stringify(next));
  return next;
}

export async function getPracticalScores(): Promise<Record<string, number>> {
  try {
    const raw = await AsyncStorage.getItem(PRACTICAL_SCORES_KEY);
    return raw ? (JSON.parse(raw) as Record<string, number>) : {};
  } catch {
    return {};
  }
}

export async function setPracticalScore(subject: string, score: number): Promise<number> {
  const clamped = Math.max(0, Math.min(DATA.maxScore, Math.round(Number.isFinite(score) ? score : 0)));
  const current = await getPracticalScores();
  await AsyncStorage.setItem(
    PRACTICAL_SCORES_KEY,
    JSON.stringify({ ...current, [subject]: clamped })
  );
  return clamped;
}

export async function getPracticalProgress(subject: string): Promise<PracticalSubjectProgress> {
  const [items, scores] = await Promise.all([
    getPracticalChecklist(subject),
    getPracticalScores(),
  ]);
  const totalItems = items.length;
  const checkedCount = items.filter((i) => i.checked).length;
  const selfScore = scores[subject] ?? 0;

  return {
    subject,
    totalItems,
    checkedCount,
    completionPct: totalItems > 0 ? Math.round((checkedCount / totalItems) * 100) : 0,
    selfScore,
    maxScore: DATA.maxScore,
    isPassing: selfScore >= DATA.passScore,
  };
}
