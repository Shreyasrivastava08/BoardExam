/**
 * Offline study pack store backed by AsyncStorage with static Metro-safe JSON imports.
 * Versioned by PACK_VERSION so APK updates refresh packs without wiping bookmarks/queues.
 */
import AsyncStorage from '@react-native-async-storage/async-storage';
import type { StudyPackDescriptive, StudyPackFlashcard, StudyPackMcq } from './studyPackLoader';

import physicsPack from '../../assets/study_packs/151-Physics.json';
import chemistryPack from '../../assets/study_packs/152-Chemistry.json';
import biologyPack from '../../assets/study_packs/153-Biology.json';
import mathPack from '../../assets/study_packs/131-Math.json';
import englishPack from '../../assets/study_packs/117-English.json';
import hindiPack from '../../assets/study_packs/101-Hindi.json';

export const PACK_VERSION = '2.1.0-rag-hi';
const VERSION_KEY = '@boardexam/pack_version';
const PACK_PREFIX = '@boardexam/packs/';
const BOOKMARKS_KEY = '@boardexam/bookmarks';
const REVIEW_QUEUE_PREFIX = '@boardexam/flashcard_queue/';

export interface CachedSubjectPack {
  subjectId: string;
  source?: string;
  mcqs: StudyPackMcq[];
  flashcards: StudyPackFlashcard[];
  descriptive?: StudyPackDescriptive[];
}

export const OFFLINE_SUBJECT_IDS = [
  '151-Physics',
  '152-Chemistry',
  '153-Biology',
  '131-Math',
  '117-English',
  '101-Hindi',
] as const;

export const BUNDLED_SUBJECT_PACKS: Record<string, CachedSubjectPack> = {
  '151-Physics': physicsPack as CachedSubjectPack,
  '152-Chemistry': chemistryPack as CachedSubjectPack,
  '153-Biology': biologyPack as CachedSubjectPack,
  '131-Math': mathPack as CachedSubjectPack,
  '117-English': englishPack as CachedSubjectPack,
  '101-Hindi': hindiPack as CachedSubjectPack,
};

export function getBundledPack(subjectId: string): CachedSubjectPack {
  if (subjectId === 'ALL') {
    const mcqs: StudyPackMcq[] = [];
    const flashcards: StudyPackFlashcard[] = [];
    const descriptive: StudyPackDescriptive[] = [];
    for (const id of OFFLINE_SUBJECT_IDS) {
      mcqs.push(...BUNDLED_SUBJECT_PACKS[id].mcqs);
      flashcards.push(...BUNDLED_SUBJECT_PACKS[id].flashcards);
      descriptive.push(...(BUNDLED_SUBJECT_PACKS[id].descriptive ?? []));
    }
    return { subjectId: 'ALL', source: 'practice', mcqs, flashcards, descriptive };
  }
  return BUNDLED_SUBJECT_PACKS[subjectId] ?? BUNDLED_SUBJECT_PACKS['151-Physics'];
}

export async function hydrateOfflinePack(
  subjectId: string,
  version = PACK_VERSION,
  seed?: CachedSubjectPack
): Promise<CachedSubjectPack> {
  const savedVersion = await AsyncStorage.getItem(VERSION_KEY);
  const raw = await AsyncStorage.getItem(`${PACK_PREFIX}${subjectId}`);
  if (raw && savedVersion === version) {
    return JSON.parse(raw) as CachedSubjectPack;
  }
  const nextPack = seed ?? getBundledPack(subjectId);
  await AsyncStorage.setItem(`${PACK_PREFIX}${subjectId}`, JSON.stringify(nextPack));
  await AsyncStorage.setItem(VERSION_KEY, version);
  return nextPack;
}

export async function getBookmarks(): Promise<string[]> {
  const raw = await AsyncStorage.getItem(BOOKMARKS_KEY);
  return raw ? (JSON.parse(raw) as string[]) : [];
}

export async function toggleBookmark(mcqId: string): Promise<string[]> {
  const current = await getBookmarks();
  const next = current.includes(mcqId) ? current.filter((id) => id !== mcqId) : [...current, mcqId];
  await AsyncStorage.setItem(BOOKMARKS_KEY, JSON.stringify(next));
  return next;
}

export async function getReviewQueue(subjectId: string): Promise<string[]> {
  const raw = await AsyncStorage.getItem(`${REVIEW_QUEUE_PREFIX}${subjectId}`);
  return raw ? (JSON.parse(raw) as string[]) : [];
}

export async function updateReviewQueue(
  subjectId: string,
  cardId: string,
  reviewAgain: boolean
): Promise<string[]> {
  const current = await getReviewQueue(subjectId);
  const next = reviewAgain
    ? Array.from(new Set([...current, cardId]))
    : current.filter((id) => id !== cardId);
  await AsyncStorage.setItem(`${REVIEW_QUEUE_PREFIX}${subjectId}`, JSON.stringify(next));
  return next;
}
