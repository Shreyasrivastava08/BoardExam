/**
 * Shared TypeScript contracts for BoardExam v2.2.0-rag upgrades.
 */

export type BloomLevel =
  | 'remember'
  | 'understand'
  | 'apply'
  | 'analyze'
  | 'evaluate'
  | 'create';

export interface StepMarkingItem {
  step: string;
  marks: number;
}

export interface ExamShiftConfig {
  mode: 'morning' | 'afternoon';
  start: string;
  end: string;
  readingMinutes: number;
  writingMinutes: number;
  labelHi: string;
}

export interface MistakeRecord {
  questionId: string;
  subject: string;
  prompt: string;
  options: string[];
  correctAnswer: string;
  explanation?: string;
  wrongCount: number;
  box: 1 | 2 | 3 | 4;
  nextReviewAt: string;
  source: 'mcq' | 'mock';
}

export interface ReadinessSummary {
  subject: string;
  theoryMarks: number;
  theoryMax: number;
  practicalMarks: number;
  practicalMax: number;
  passTheory: number;
  passPractical: number;
  totalPct: number;
  isPassing: boolean;
  isDistinction: boolean;
}

export interface PracticalChecklistItem {
  id: string;
  subject: string;
  category: 'experiment' | 'viva';
  titleHi: string;
  checked?: boolean;
}

export interface MindMapNode {
  id: string;
  title: string;
  children?: MindMapNode[];
}

export interface ArtifactManifestEntry {
  id: string;
  subject: string;
  artifactType: 'audio' | 'mindmap' | 'infographic' | 'table' | 'deck';
  titleHi: string;
  status: 'ready' | 'pending_export';
  delivery: 'bundled' | 'on_demand_cache';
  localPath: string;
  sizeBytes: number;
  ncertVerifyNote?: boolean;
}

export interface LanguageDrillItem {
  id: string;
  subject: '101-Hindi' | '117-English';
  category: string;
  marksHint?: string;
  prompt: string;
  answer: string;
  checklist?: string[];
}
