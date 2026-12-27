/**
 * Offline study pack store backed by AsyncStorage with 151-Physics fallback data.
 * Versioned by manifest string so APK updates refresh packs without wiping progress.
 */
import AsyncStorage from '@react-native-async-storage/async-storage';
import type { StudyPackFlashcard, StudyPackMcq } from './studyPackLoader';

const VERSION_KEY = '@boardexam/pack_version';
const PACK_PREFIX = '@boardexam/packs/';
const BOOKMARKS_KEY = '@boardexam/bookmarks';
const REVIEW_QUEUE_PREFIX = '@boardexam/flashcard_queue/';

export interface CachedSubjectPack {
  subjectId: string;
  mcqs: StudyPackMcq[];
  flashcards: StudyPackFlashcard[];
}

export const FALLBACK_PHYSICS_PACK: CachedSubjectPack = {
  subjectId: '151-Physics',
  mcqs: [
    {
      id: 'phy-sample-001',
      unit: 'Electrostatics',
      question: 'What is the SI unit of electric flux?',
      options: ['N m² / C', 'J / C', 'V / m', 'C / m²'],
      answer_index: 0,
      explanation: 'Electric flux Φ = E · A, so unit is (N/C)·m² = N m²/C.',
    },
    {
      id: 'phy-sample-002',
      unit: 'Optics',
      question: 'Which phenomenon explains the splitting of white light in a prism?',
      options: ['Interference', 'Dispersion', 'Polarization', 'Diffraction'],
      answer_index: 1,
      explanation: 'Refractive index depends on wavelength, causing dispersion.',
    },
  ],
  flashcards: [
    { id: 'phy-fc-001', unit: 'Electrostatics', front: "Gauss's Law", back: 'Φ = ∮ E·dA = q_enclosed / ε₀' },
    { id: 'phy-fc-002', unit: 'Optics', front: "Snell's Law", back: 'n₁ sin(i) = n₂ sin(r)' },
  ],
};

export async function hydrateOfflinePack(subjectId: string, version = '1.0', seed?: CachedSubjectPack): Promise<CachedSubjectPack> {
  const savedVersion = await AsyncStorage.getItem(VERSION_KEY);
  const raw = await AsyncStorage.getItem(`${PACK_PREFIX}${subjectId}`);
  if (raw && savedVersion === version) {
    return JSON.parse(raw) as CachedSubjectPack;
  }
  const nextPack = seed ?? FALLBACK_PHYSICS_PACK;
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

export async function updateReviewQueue(subjectId: string, cardId: string, reviewAgain: boolean): Promise<string[]> {
  const current = await getReviewQueue(subjectId);
  const next = reviewAgain
    ? Array.from(new Set([...current, cardId]))
    : current.filter((id) => id !== cardId);
  await AsyncStorage.setItem(`${REVIEW_QUEUE_PREFIX}${subjectId}`, JSON.stringify(next));
  return next;
}
