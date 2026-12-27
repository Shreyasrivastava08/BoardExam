import biologyBundle from '../../assets/bundles/biology.json';
import chemistryBundle from '../../assets/bundles/chemistry.json';
import englishBundle from '../../assets/bundles/english.json';
import hindiBundle from '../../assets/bundles/hindi.json';
import mathsBundle from '../../assets/bundles/maths.json';
import physicsBundle from '../../assets/bundles/physics.json';
import type { QuestionsBundle, SubjectSlug } from '../types';

export interface SubjectMeta {
  slug: SubjectSlug;
  label: string;
  code: string;
  defaultMarks: number;
}

export const SUBJECT_LIST: SubjectMeta[] = [
  { slug: 'physics', label: 'Physics', code: '151', defaultMarks: 70 },
  { slug: 'chemistry', label: 'Chemistry', code: '152', defaultMarks: 70 },
  { slug: 'biology', label: 'Biology', code: '153', defaultMarks: 70 },
  { slug: 'maths', label: 'Maths', code: '131', defaultMarks: 100 },
  { slug: 'english', label: 'English', code: '117', defaultMarks: 100 },
  { slug: 'hindi', label: 'Hindi', code: '101/102', defaultMarks: 100 },
];

export const SUBJECT_BUNDLES: Record<SubjectSlug, QuestionsBundle> = {
  physics: physicsBundle as QuestionsBundle,
  chemistry: chemistryBundle as QuestionsBundle,
  biology: biologyBundle as QuestionsBundle,
  maths: mathsBundle as QuestionsBundle,
  english: englishBundle as QuestionsBundle,
  hindi: hindiBundle as QuestionsBundle,
};
