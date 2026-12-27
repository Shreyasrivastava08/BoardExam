import rawBundle from '../../assets/questions_bundle.json';
import type { QuestionItem, QuestionsBundle } from '../types';

export const bundle = rawBundle as QuestionsBundle;

export const questionsById: Record<number, QuestionItem> = Object.fromEntries(
  bundle.questions.map((q) => [q.id, q])
);

export const chapterNames: string[] = [
  'All',
  ...Array.from(new Set(bundle.questions.map((q) => q.chapter))),
];
